"""Opta Box Clearance Relief Model (xClearance), model step (v3).

Validation (v3): every model uses the same 5 match folds. Each fold model picks its rounds on an
inner hold-out of training matches, never on the fold it scores, and every stored prediction comes
from the model that did not see that match (cross_quality on clearances included).

Models:
  1. xDelivery     P(shot within 10 s | delivery + team priors) -> cross_quality
  2. xRelief_pre   P(relief within 10 s | situation + siege + team priors), distilled: trained on the
                   nested out-of-fold xRelief_post probability instead of the 0/1 outcome (same expectation,
                   far less noise), scored against the real outcome
  3. xRelief_post  P(relief within 10 s | situation + execution)
  4. xPass_clear   P(defending team wins second ball | situation + execution + attack shape)
  5. xShot_25s     P(opponent shot within 25 s | situation + execution + team shot priors), trained on all
                   box clearances (qualifying flag as a feature), evaluated on qualifying ones
  6. Markov chain  12-state absorbing chain on post-clearance sequences -> P(shot | landing state)
  7. Glicko-2      Clearer vs attacking team across weekly rating periods

Run:  python opta_model.py
Out:  out/opta/scored.parquet, model_eval.csv, markov_*.csv, glicko.csv, model_*.txt
"""
import math
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.model_selection import GroupKFold

OUT = Path(__file__).parent / "out" / "opta"

CAT = ["zone", "delivery", "delivery_action", "body", "competition", "season", "lane"]
DEL_FEATS = [
    "delivery", "delivery_action", "delivery_x", "delivery_y", "delivery_end_x", "delivery_end_y",
    "del_dist_goal", "del_len", "del_angle", "del_from_byline", "del_cutback", "del_cross_face",
    "del_chipped", "del_long", "att_shot_prior", "def_shot_concede_prior", "competition", "season",
    "att_home", "del_recent_60s", "del_minute",
]
PRE = [
    "zone", "x", "y", "dist_goal", "delivery", "delivery_action", "delivery_x", "delivery_y",
    "delivery_end_x", "delivery_end_y", "del_from_byline", "del_cutback", "del_cross_face",
    "del_chipped", "del_long", "cross_quality", "delivery_dt", "first_contact",
    "headed", "body", "contested", "opp_box_5s", "siege_15s", "opp_shots_60s",
    "gk_clear", "gk_touch", "gk_zone", "score_diff", "minute",
    "def_relief_prior", "att_repressure_prior", "competition", "season",
    "def_home", "del_recent_60s", "ball_from_target", "clear_far_side", "clear_y_rel",
]
POST = PRE + [
    "land_x", "land_y", "land_dist", "length", "angle", "abs_angle", "gain_x",
    "land_in_own_third", "land_dist_sideline", "lane", "out_of_play",
    "def_sb_prior", "att_sb_concede_prior", "land_switch", "land_y_rel",
]
# Raw-event attack shape (opta_data.py v3). Only the second-ball model gains from these.
SHAPE = [
    "poss_dur", "poss_passes", "poss_start_x", "att_ft_players_30s", "att_df_fwd_60s", "def_box_players_10s",
    "shot_between", "opp_touches_between", "def_touches_between", "def_aerial_won", "man_diff",
]
XPASS = POST + SHAPE
SHOT = POST + ["att_shot25_prior", "def_shot25_prior", "qualifies"]

PARAMS = dict(
    objective="binary",
    learning_rate=0.02,
    num_leaves=31,
    min_child_samples=50,
    feature_fraction=0.8,
    bagging_fraction=0.8,
    bagging_freq=1,
    lambda_l2=8.0,
    verbose=-1,
    seed=7,
)
MAX_ROUNDS = 2000
N_FOLDS = 5
INNER_VALID = 0.15  # share of training matches held out for early stopping

# Per-model overrides, picked by a grid on out-of-fold log loss (see BOX_RELIEF_OPTA.md 2.3)
_TUNED = dict(learning_rate=0.03, feature_fraction=0.7)
MODEL_PARAMS = {
    "xDelivery":    {**_TUNED, "num_leaves": 15, "min_child_samples": 50,  "lambda_l2": 8.0},
    "xRelief_pre":  {**_TUNED, "num_leaves": 31, "min_child_samples": 200, "lambda_l2": 8.0},
    "xRelief_post": {**_TUNED, "num_leaves": 7,  "min_child_samples": 50,  "lambda_l2": 8.0},
    "xPass_clear":  {**_TUNED, "num_leaves": 15, "min_child_samples": 50,  "lambda_l2": 8.0},
    "xShot_25s":    {**_TUNED, "num_leaves": 7,  "min_child_samples": 100, "lambda_l2": 20.0},
}


def match_folds(match_ids, seed=7):
    """Deterministic match -> fold map shared by every model."""
    m = np.array(sorted(set(match_ids)))
    rng = np.random.default_rng(seed)
    rng.shuffle(m)
    fold = {mid: i % N_FOLDS for i, mid in enumerate(m)}
    rng2 = np.random.default_rng(seed + 1)
    inner = {mid: rng2.random() < INNER_VALID for mid in m}
    return fold, inner


def prep(df, feats):
    X = df[feats].copy()
    for c in feats:
        if c in CAT or X[c].dtype == object or pd.api.types.is_string_dtype(X[c]):
            X[c] = X[c].astype("category")
        elif X[c].dtype == bool:
            X[c] = X[c].astype(float)
    return X


def add_delivery_geom(df):
    df = df.copy()
    df["del_dist_goal"] = np.hypot(df["delivery_end_x"] - 52.5, df["delivery_end_y"])
    df["del_len"] = np.hypot(df["delivery_end_x"] - df["delivery_x"], df["delivery_end_y"] - df["delivery_y"])
    df["del_angle"] = np.degrees(np.arctan2(df["delivery_end_y"] - df["delivery_y"],
                                            df["delivery_end_x"] - df["delivery_x"]))
    return df


def add_match_prior(df, group_col, target_col, out_col, k=25.0):
    """Leak-free Bayesian-smoothed expanding prior from strictly prior matches."""
    df = df.sort_values(["date", "match_id", "period", "t"]).reset_index(drop=True)
    global_mean = float(df[target_col].mean())
    m = df.groupby([group_col, "date", "match_id"], sort=False)[target_col].agg(["sum", "count"]).reset_index()
    m = m.sort_values([group_col, "date", "match_id"])
    m["cum_sum"] = m.groupby(group_col)["sum"].cumsum() - m["sum"]
    m["cum_cnt"] = m.groupby(group_col)["count"].cumsum() - m["count"]
    m[out_col] = (m["cum_sum"] + k * global_mean) / (m["cum_cnt"] + k)
    return df.merge(m[[group_col, "match_id", out_col]], on=[group_col, "match_id"], how="left")


def compute_ece(y, p, n_bins=10):
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for lo, hi in zip(bins[:-1], bins[1:]):
        mask = (p >= lo) & (p < hi if hi < 1.0 else p <= hi)
        if mask.any():
            ece += (mask.sum() / len(y)) * abs(y[mask].mean() - p[mask].mean())
    return float(ece)


def oof(df, feats, target, name, evals, train_mask=None, folds=None, params=None, soft=None, soft_full=None,
        eval_mask=None):
    """Out-of-fold predictions on every row. Returns (p, fold_models) with fold_models[f] trained without fold f.

    soft: optional {fold: probability array} used as training labels for that fold's model (distillation),
    soft_full: probability labels for the production model. Evaluation always uses the real target.
    """
    fold_of, inner_of = folds
    params = {**PARAMS, **MODEL_PARAMS.get(name, {}), **(params or {})}
    if soft is not None:
        params["objective"] = "cross_entropy"
    y = df[target].astype(float).values
    ok = ~np.isnan(y)
    if train_mask is not None:
        ok = ok & train_mask
    X = prep(df, feats)
    f_arr = df["match_id"].map(fold_of).values
    inner = df["match_id"].map(inner_of).values.astype(bool)
    p = np.full(len(df), np.nan)
    models, best_iters = [], []
    for f in range(N_FOLDS):
        tr = ok & (f_arr != f) & ~inner
        va = ok & (f_arr != f) & inner
        te = f_arr == f
        lab = y if soft is None else np.where(np.isnan(soft[f]), y, soft[f])
        m = lgb.train(
            params,
            lgb.Dataset(X[tr], lab[tr]),
            num_boost_round=MAX_ROUNDS,
            valid_sets=[lgb.Dataset(X[va], lab[va])],
            callbacks=[lgb.early_stopping(100, verbose=False)],
        )
        p[te] = m.predict(X[te], num_iteration=m.best_iteration)
        models.append(m)
        best_iters.append(m.best_iteration)

    # Production model on all labelled rows; rounds scaled up for the larger training set
    avg_iter = max(50, int(np.mean(best_iters) / (1.0 - INNER_VALID) * (N_FOLDS / (N_FOLDS - 1))))
    lab = y if soft_full is None else soft_full
    full = lgb.train(params, lgb.Dataset(X[ok], lab[ok]), num_boost_round=avg_iter)
    full.save_model(str(OUT / f"model_{name}.txt"))

    imp = pd.Series(full.feature_importance("gain"), index=feats).sort_values(ascending=False)
    ev = ok if eval_mask is None else (~np.isnan(y) & eval_mask)
    base = df.loc[ev].groupby("competition")[target].transform("mean").values
    evals.append(dict(
        model=name, n=int(ev.sum()), rate=float(y[ev].mean()),
        auc=float(roc_auc_score(y[ev], p[ev])),
        brier=float(brier_score_loss(y[ev], p[ev])),
        brier_base=float(brier_score_loss(y[ev], base)),
        logloss=float(log_loss(y[ev], p[ev])),
        ece=compute_ece(y[ev], p[ev]),
        best_rounds=avg_iter,
        top_features=", ".join(imp.index[:6]),
    ))
    imp.rename("gain").to_csv(OUT / f"importance_{name}.csv")
    return p, models


def nested_teacher(df, feats, target, name, train_mask, folds):
    """For each outer fold f, out-of-fold predictions of `name` on the other folds' rows, from models that
    never saw fold f or the row's own fold. Lets a student train on teacher probabilities without leakage."""
    fold_of, inner_of = folds
    params = {**PARAMS, **MODEL_PARAMS.get(name, {})}
    y = df[target].astype(float).values
    ok = ~np.isnan(y) & train_mask
    X = prep(df, feats)
    f_arr = df["match_id"].map(fold_of).values
    inner = df["match_id"].map(inner_of).values.astype(bool)
    out = {}
    for f in range(N_FOLDS):
        t = np.full(len(df), np.nan)
        for g in range(N_FOLDS):
            if g == f:
                continue
            base = ok & (f_arr != f) & (f_arr != g)
            m = lgb.train(params, lgb.Dataset(X[base & ~inner], y[base & ~inner]), num_boost_round=MAX_ROUNDS,
                          valid_sets=[lgb.Dataset(X[base & inner], y[base & inner])],
                          callbacks=[lgb.early_stopping(100, verbose=False)])
            idx = f_arr == g
            t[idx] = m.predict(X[idx], num_iteration=m.best_iteration)
        out[f] = t
    return out


def predict_by_fold(models, X, match_ids, fold_of):
    """Score rows with the fold model that never saw their match."""
    f_arr = match_ids.map(fold_of).values
    p = np.full(len(X), np.nan)
    for f, m in enumerate(models):
        idx = f_arr == f
        if idx.any():
            p[idx] = m.predict(X[idx], num_iteration=m.best_iteration)
    return p


# ---------------------------------------------------------------- context features
def home_flag(df, team_col):
    """1 if `team_col` is the home side (match_id = '<season>::<date>_<Home> - <Away>')."""
    home = df["match_id"].str.split("::", n=1).str[1].str.split("_", n=1).str[1].str.split(" - ", n=1).str[0]
    return (df[team_col].astype(str).str.strip() == home.str.strip()).astype(float)


def recent_count(keys_t, ref, window):
    """For each ref row, count rows in keys_t (same key) with t in [t_ref - window, t_ref)."""
    out = np.zeros(len(ref))
    groups = keys_t.groupby("key")["t"].apply(lambda s: np.sort(s.values)).to_dict()
    for i, (k, t) in enumerate(zip(ref["key"].values, ref["t"].values)):
        arr = groups.get(k)
        if arr is not None:
            out[i] = np.searchsorted(arr, t, side="left") - np.searchsorted(arr, t - window, side="left")
    return out


def add_context(dl, clr):
    dl, clr = dl.copy(), clr.copy()
    # Home flag: team names live on clearances, map squad_id -> team per match
    names = pd.concat([clr[["match_id", "squad_id", "team"]],
                       clr[["match_id", "opp_squad_id", "opp_team"]].set_axis(["match_id", "squad_id", "team"], axis=1)])
    names = names.drop_duplicates(["match_id", "squad_id"])
    dl = dl.merge(names.rename(columns={"squad_id": "att_squad_id", "team": "att_team"}),
                  on=["match_id", "att_squad_id"], how="left")
    dl["att_home"] = home_flag(dl, "att_team").where(dl["att_team"].notna())
    clr["def_home"] = home_flag(clr, "team")

    # Repeat deliveries: attacking team's box deliveries in the 60 s before this one
    dl["key"] = dl["match_id"] + "|" + dl["period"].astype(str) + "|" + dl["att_squad_id"].astype(str)
    dl["del_recent_60s"] = recent_count(dl[["key", "t"]], dl[["key", "t"]], 60.0)
    dl["del_minute"] = dl["t"].clip(upper=3600) / 60.0 + 45.0 * (dl["period"].clip(upper=2) - 1)
    ref = pd.DataFrame({
        "key": clr["match_id"] + "|" + clr["period"].astype(str) + "|" + clr["opp_squad_id"].astype(str),
        "t": clr["t"] - clr["delivery_dt"],
    })
    clr["del_recent_60s"] = recent_count(dl[["key", "t"]], ref, 60.0)
    dl = dl.drop(columns=["key"])

    # Geometry in the defending frame: delivery coords are stored in the attacking frame
    tgt_x, tgt_y = -clr["delivery_end_x"], -clr["delivery_end_y"]
    side = np.sign(-clr["delivery_y"]).replace(0, 1.0)  # +1 = cross came from our left
    clr["ball_from_target"] = np.hypot(clr["x"] - tgt_x, clr["y"] - tgt_y)
    clr["clear_far_side"] = (np.sign(clr["y"]) != side).astype(float)
    clr["clear_y_rel"] = clr["y"] * side
    clr["land_switch"] = (np.sign(clr["land_y"]) != side).astype(float).where(clr["land_y"].notna())
    clr["land_y_rel"] = clr["land_y"] * side
    return dl, clr


# ---------------------------------------------------------------- Markov chain
TRANSIENT = ["D-BOX", "D-D3-W", "D-D3-H", "D-D3-C", "O-BOX", "O-D3-W", "O-D3-H", "O-D3-C", "CORNER_AG", "SP_AG"]
ABSORB = ["SHOT", "RELIEF"]
STATES = TRANSIENT + ABSORB
OWN_THIRD = -17.5
BOX_X, BOX_Y, SIX_Y = -34.65, 20.16, 9.16


def ev_state(r):
    if r.action_lbl == "SHOT" and not r.by_def:
        return "SHOT"
    if r.action_lbl == "CORNER" and not r.by_def:
        return "CORNER_AG"
    if r.action_lbl in ("THROW_IN", "FREE_KICK") and not r.by_def and r.x <= OWN_THIRD:
        return "SP_AG"
    if r.action_lbl in ("GOAL_KICK", "THROW_IN", "FREE_KICK") and r.by_def:
        return "RELIEF"
    if r.x > OWN_THIRD:
        return "RELIEF"
    p = "D" if r.by_def else "O"
    if r.x <= BOX_X and abs(r.y) <= BOX_Y:
        return f"{p}-BOX"
    ln = "C" if abs(r.y) <= SIX_Y else ("H" if abs(r.y) <= BOX_Y else "W")
    return f"{p}-D3-{ln}"


def build_markov(seq):
    seq = seq.sort_values(["match_id", "clear_idx", "dt"]).reset_index(drop=True)
    st = [ev_state(r) for r in seq.itertuples(index=False)]
    ix = {s: i for i, s in enumerate(STATES)}
    C_league = np.zeros((len(STATES), len(STATES)))
    C_opp = {}
    first_state = {}

    for key, idx_list in seq.groupby(["match_id", "clear_idx"], sort=False).indices.items():
        chain = []
        for i in idx_list:
            v = st[i]
            if not chain or chain[-1] != v:
                chain.append(v)
            if v in ABSORB:
                break
        if chain[-1] not in ABSORB:
            chain.append("RELIEF")
        first_state[key] = chain[0]
        opp = seq["opp_squad_id"].values[idx_list[0]]
        M = C_opp.setdefault(opp, np.zeros((len(STATES), len(STATES))))
        for a, b in zip(chain[:-1], chain[1:]):
            C_league[ix[a], ix[b]] += 1
            M[ix[a], ix[b]] += 1

    def absorb(C):
        row_sums = C.sum(axis=1, keepdims=True)
        P = np.divide(C, np.where(row_sums == 0, 1, row_sums))
        nt = len(TRANSIENT)
        Q = P[:nt, :nt]
        R = P[:nt, nt:]
        I = np.eye(nt)
        B = np.linalg.solve(I - Q + 1e-12 * I, R)
        out = {TRANSIENT[i]: float(B[i, 0]) for i in range(nt)}
        out["SHOT"] = 1.0
        out["RELIEF"] = 0.0
        return P, out

    P_league, abs_league = absorb(C_league)
    pd.DataFrame(P_league, index=STATES, columns=STATES).to_csv(OUT / "markov_matrix.csv")
    pd.Series(abs_league, name="p_shot").to_csv(OUT / "markov_absorption.csv")

    row_totals = C_league.sum(axis=1, keepdims=True)
    P_prior = np.divide(C_league, np.where(row_totals == 0, 1, row_totals))
    team_rows = []
    for opp, C_t in C_opp.items():
        C_shrunk = C_t + 30.0 * P_prior
        _, abs_t = absorb(C_shrunk)
        abs_t["opp_squad_id"] = opp
        abs_t["n_events"] = int(C_t.sum())
        team_rows.append(abs_t)
    pd.DataFrame(team_rows).to_csv(OUT / "markov_teams.csv", index=False)
    return first_state, abs_league


# ---------------------------------------------------------------- Glicko-2
SCALE = 173.7178
TAU = 0.5


def g_phi(phi):
    return 1.0 / math.sqrt(1.0 + 3.0 * (phi ** 2) / (math.pi ** 2))


def e_mu(mu, mu_j, phi_j):
    return 1.0 / (1.0 + math.exp(-g_phi(phi_j) * (mu - mu_j)))


def update_glicko(mu, phi, sigma, games):
    if not games:
        phi_new = math.sqrt(phi ** 2 + sigma ** 2)
        return mu, min(phi_new, 350.0 / SCALE), sigma
    v_inv = 0.0
    delta_sum = 0.0
    for mu_j, phi_j, s in games:
        g = g_phi(phi_j)
        e = e_mu(mu, mu_j, phi_j)
        v_inv += (g ** 2) * e * (1.0 - e)
        delta_sum += g * (s - e)
    v = 1.0 / max(v_inv, 1e-9)
    delta = v * delta_sum

    a = math.log(sigma ** 2)
    def f(x):
        ex = math.exp(x)
        num = ex * (delta ** 2 - phi ** 2 - v - ex)
        den = 2.0 * ((phi ** 2 + v + ex) ** 2)
        return num / den - (x - a) / (TAU ** 2)

    A = a
    if delta ** 2 > phi ** 2 + v:
        B = math.log(delta ** 2 - phi ** 2 - v)
    else:
        k = 1
        while f(a - k * TAU) < 0:
            k += 1
        B = a - k * TAU
    fa, fb = f(A), f(B)
    while abs(B - A) > 1e-6:
        C = A + (A - B) * fa / (fb - fa)
        fc = f(C)
        if fc * fb <= 0:
            A, fa = B, fb
        else:
            fa /= 2.0
        B, fb = C, fc
    sigma_new = math.exp(A / 2.0)
    phi_star = math.sqrt(phi ** 2 + sigma_new ** 2)
    phi_new = 1.0 / math.sqrt(1.0 / (phi_star ** 2) + 1.0 / v)
    mu_new = mu + (phi_new ** 2) * delta_sum
    return mu_new, phi_new, sigma_new


def run_glicko(clr):
    q = clr[clr["qualifies"]].copy()
    q["dt_date"] = pd.to_datetime(q["date"], errors="coerce")
    q["week"] = q["dt_date"].dt.strftime("%Y-W%V").fillna("unknown")
    q = q.sort_values(["week", "match_id", "period", "t"])

    players, teams = {}, {}
    init = lambda: [0.0, 350.0 / SCALE, 0.06]

    for _, wk in q.groupby("week", sort=True):
        p_games, t_games = {}, {}
        for r in wk.itertuples(index=False):
            pid, tid = r.player_id, r.opp_squad_id
            players.setdefault(pid, init())
            teams.setdefault(tid, init())
            mu_p, phi_p, _ = players[pid]
            mu_t, phi_t, _ = teams[tid]
            s = float(r.relief_10s)
            p_games.setdefault(pid, []).append((mu_t, phi_t, s))
            t_games.setdefault(tid, []).append((mu_p, phi_p, 1.0 - s))
        for pid, gs in p_games.items():
            players[pid] = list(update_glicko(*players[pid], gs))
        for tid, gs in t_games.items():
            teams[tid] = list(update_glicko(*teams[tid], gs))

    rows = []
    for ent, d in [("P", players), ("T", teams)]:
        for eid, (mu, phi, sig) in d.items():
            rows.append(dict(entity=ent, id=eid, rating=1500.0 + SCALE * mu,
                             rd=SCALE * phi, vol=sig))
    pd.DataFrame(rows).to_csv(OUT / "glicko.csv", index=False)


def main():
    open_play = "--open-play" in sys.argv
    clr = pd.read_parquet(OUT / "clearances.parquet")
    dl = pd.read_parquet(OUT / "deliveries.parquet")
    seq = pd.read_parquet(OUT / "sequences.parquet")

    if open_play:
        clr = clr[clr["delivery"] == "Open play"].reset_index(drop=True)
        dl = dl[dl["delivery"] == "Open play"].reset_index(drop=True)
        keys = set(zip(clr["match_id"], clr["clear_idx"]))
        seq = seq[[(m, c) in keys for m, c in zip(seq["match_id"], seq["clear_idx"])]].reset_index(drop=True)
        print(f"[Open Play Only] Deliveries: {len(dl):,} | Clearances: {len(clr):,} (qualifies: {clr['qualifies'].sum():,})")

    evals = []
    folds = match_folds(pd.concat([dl["match_id"], clr["match_id"]]).unique())
    dl, clr = add_context(dl, clr)

    # 1. Delivery Shot-Threat (cross_quality) with leak-free team priors
    dl = add_delivery_geom(dl)
    dl = add_match_prior(dl, "att_squad_id", "shot_10s", "att_shot_prior", k=30.0)
    dl = add_match_prior(dl, "def_squad_id", "shot_10s", "def_shot_concede_prior", k=30.0)
    p_del, del_models = oof(dl, DEL_FEATS, "shot_10s", "xDelivery", evals, folds=folds)
    dl["cross_quality"] = p_del

    clr = add_delivery_geom(clr)
    # Map prior-match delivery priors onto clearances
    att_pr = dl[["att_squad_id", "match_id", "att_shot_prior"]].drop_duplicates(["att_squad_id", "match_id"])
    def_pr = dl[["def_squad_id", "match_id", "def_shot_concede_prior"]].drop_duplicates(["def_squad_id", "match_id"])
    clr = clr.merge(att_pr, left_on=["opp_squad_id", "match_id"], right_on=["att_squad_id", "match_id"], how="left")
    clr = clr.merge(def_pr, left_on=["squad_id", "match_id"], right_on=["def_squad_id", "match_id"], how="left")
    clr["att_home"] = 1.0 - clr["def_home"]
    clr["del_minute"] = clr["minute"].astype(float)
    clr["cross_quality"] = predict_by_fold(del_models, prep(clr, DEL_FEATS), clr["match_id"], folds[0])

    # Leak-free clearance team priors
    clr = add_match_prior(clr, "squad_id", "relief_10s", "def_relief_prior", k=25.0)
    clr = add_match_prior(clr, "opp_squad_id", "relief_10s", "att_repressure_prior", k=25.0)
    clr["att_repressure_prior"] = 1.0 - clr["att_repressure_prior"]
    clr["sb_fill"] = clr["second_ball_won"].fillna(clr["second_ball_won"].mean())
    clr = add_match_prior(clr, "squad_id", "sb_fill", "def_sb_prior", k=25.0)
    clr = add_match_prior(clr, "opp_squad_id", "sb_fill", "att_sb_concede_prior", k=25.0)

    qual = clr["qualifies"].values

    # 3. xRelief_post (fitted first: it is the teacher for xRelief_pre)
    post_evals = []
    p_post, _ = oof(clr, POST, "relief_10s", "xRelief_post", post_evals, train_mask=qual, folds=folds)
    clr["xRelief_post"] = p_post

    # 2. xRelief_pre, distilled from xRelief_post: E[relief | situation] = E[xRelief_post | situation]
    teacher = nested_teacher(clr, POST, "relief_10s", "xRelief_post", qual, folds)
    p_pre, _ = oof(clr, PRE, "relief_10s", "xRelief_pre", evals, train_mask=qual, folds=folds,
                   soft=teacher, soft_full=p_post)
    evals += post_evals
    clr["xRelief_pre"] = p_pre
    clr["relief_oe"] = clr["relief_10s"] - clr["xRelief_pre"]
    clr["execution"] = clr["xRelief_post"] - clr["xRelief_pre"]

    # 4. xPass_clear (second ball won)
    p_sb, _ = oof(clr, XPASS, "second_ball_won", "xPass_clear", evals, train_mask=qual, folds=folds)
    clr["xPass_clear"] = p_sb
    clr["second_ball_oe"] = clr["second_ball_won"] - clr["xPass_clear"]

    # 5. xShot_25s (direct 25-second shot suppression)
    clr = add_match_prior(clr, "opp_squad_id", "shot_25s", "att_shot25_prior", k=25.0)
    clr = add_match_prior(clr, "squad_id", "shot_25s", "def_shot25_prior", k=25.0)
    p_sh25, _ = oof(clr, SHOT, "shot_25s", "xShot_25s", evals, folds=folds, eval_mask=clr["qualifies"].values)
    clr["xShot_25s"] = p_sh25

    # 6. Markov chain
    first_state, abs_league = build_markov(seq)
    clr["markov_state"] = [first_state.get((r.match_id, r.clear_idx), "RELIEF") for r in clr.itertuples(index=False)]
    clr["markov_shot"] = clr["markov_state"].map(abs_league).fillna(0.0)

    # 7. Glicko-2
    run_glicko(clr)

    clr.to_parquet(OUT / "scored.parquet", index=False)
    eval_df = pd.DataFrame(evals)
    eval_df.to_csv(OUT / "model_eval.csv", index=False)
    print(eval_df.to_string(index=False))


if __name__ == "__main__":
    main()
