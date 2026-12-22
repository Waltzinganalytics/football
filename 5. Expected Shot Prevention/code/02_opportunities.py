"""xPrevention 1.2 step 2: the opportunity table.

One row per eligible opponent ball, built BEFORE looking at what the keeper did, so interventions and
no-intervention controls come from the same generator. Features are limited to what is known as the ball
is played: where from, which direction, what kind of delivery, the play before it, score, time, form.
Where the ball ended is stored only under the prefix `post_` and is never a model feature: when a keeper
takes a ball, the recorded end point is the place it was taken.

Output: data/opportunities.parquet, data/gk_minutes.parquet
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = ROOT / "data"
CFG = yaml.safe_load(open(ROOT / "config/model.yaml"))
TAX = yaml.safe_load(open(ROOT / "config/taxonomy.yaml"))
RESP = {t: r for r, ts in TAX["response"].items() for t in ts}
ORIGINS, RESPONSES = TAX["origin"], list(TAX["response"])
OFFSET = {1: 0, 2: 3000, 3: 6000, 4: 7000}
BASE = {1: 0, 2: 45, 3: 90, 4: 105}
STATE = [1, 2, 3, 61]
SAVE = [10, 13, 14, 15, 16]
TOUCH = [1, 2, 3, 7, 8, 10, 11, 12, 41, 49, 52, 54, 59, 61, 74]
LOOKBACK = 8.0


def load_events() -> pd.DataFrame:
    ev = pd.read_parquet(D / "events.parquet").sort_values(["match_id", "idx"]).reset_index(drop=True)
    ev["row"] = np.arange(len(ev))
    ev["clock"] = ev.period.map(BASE) * 60 + ev.t - ev.period.map(OFFSET)
    return ev


def shot_table(ev: pd.DataFrame) -> pd.DataFrame:
    """Every shot, own goals excluded, all counted the same. A penalty is dated to the foul that caused it."""
    sh = ev[ev.type_id.isin([13, 14, 15, 16]) & (ev.q_own_goal == 0)]
    sh = sh[["match_id", "team_id", "row", "period", "t", "q_penalty"]].sort_values("row")
    fouls = ev[(ev.type_id == 4) & (ev.outcome == 0)][["match_id", "period", "opp_id", "row", "t"]]
    fouls = fouls.rename(columns={"opp_id": "team_id", "row": "f_row", "t": "f_t"}).sort_values("f_row")
    sh = pd.merge_asof(sh, fouls, left_on="row", right_on="f_row", by=["match_id", "period", "team_id"],
                       allow_exact_matches=False)
    won = (sh.q_penalty == 1) & ((sh.t - sh.f_t) <= CFG["horizons"]["penalty_lookback_seconds"])
    sh.loc[won, "row"], sh.loc[won, "t"] = sh.f_row[won], sh.f_t[won]
    sh["row"] = sh.row.astype(int)
    return sh.sort_values(["row"])


def outcome(df: pd.DataFrame, sh: pd.DataFrame, team_col: str, seconds: float) -> np.ndarray:
    """1 if the team in team_col shoots after the ball, inside the window and the same period."""
    shot = np.zeros(len(df), "int8")
    groups = {k: (g.row.values, g.t.values) for k, g in sh.groupby(["match_id", "period", "team_id"])}
    pos = pd.Series(np.arange(len(df)), index=df.index)
    for k, g in df.groupby(["match_id", "period", team_col]):
        if k in groups:
            rows, ts = groups[k]
            a = np.searchsorted(rows, g.row.values, side="right")
            shot[pos[g.index].values] = np.searchsorted(ts, g.t.values + seconds, side="right") > a
    return shot


def keeper_responses(ev: pd.DataFrame) -> pd.DataFrame:
    """Keeper actions tied to the opponent ball they answer (linking rule unchanged from 1.0)."""
    act = ev[(ev.is_gk == 1) & ev.type_id.isin(RESP) & ~((ev.type_id == 4) & (ev.outcome == 1))]
    act = act[["match_id", "period", "row", "t", "team_id", "opp_id", "player_id", "type_id", "outcome", "x", "y"]]
    st = ev[ev.type_id.isin(STATE)][["match_id", "period", "row", "t", "team_id"]]
    st = st.rename(columns={"row": "s_row", "t": "s_t", "team_id": "s_team"})
    act = pd.merge_asof(act, st, left_on="row", right_on="s_row", by=["match_id", "period"], allow_exact_matches=False)
    tc = ev[ev.type_id.isin(TOUCH)][["match_id", "row", "team_id"]].rename(columns={"row": "o_row", "team_id": "o_team"})
    act = pd.merge_asof(act, tc, left_on="row", right_on="o_row", by="match_id", allow_exact_matches=False)
    sv = ev[ev.type_id.isin(SAVE)][["match_id", "period", "row", "t"]].rename(columns={"row": "v_row", "t": "v_t"})
    act = pd.merge_asof(act, sv, left_on="row", right_on="v_row", by=["match_id", "period"], allow_exact_matches=False)
    ok = ((act.s_team == act.opp_id) & (act.t - act.s_t <= LOOKBACK)
          & ~((act.o_row > act.s_row) & (act.o_team == act.team_id))
          & ~((act.v_row > act.s_row) | (act.t - act.v_t <= 3)))
    act = act[ok].drop_duplicates("s_row")
    act["response"] = act.type_id.map(RESP)
    return act.rename(columns={"row": "a_row", "type_id": "a_type", "outcome": "post_outcome", "x": "post_ax",
                               "y": "post_ay", "player_id": "act_gk"})[
        ["s_row", "a_row", "a_type", "response", "act_gk", "post_outcome", "post_ax", "post_ay"]].astype({"s_row": int})


def keeper_minutes(ev: pd.DataFrame) -> pd.DataFrame:
    end = ev.groupby("match_id").clock.max().clip(lower=5400)
    g = ev[ev.is_gk == 1].groupby(["season", "match_id", "team_id", "player_id"]).agg(
        name=("player_name", "last"), first=("clock", "min"), last=("clock", "max")).reset_index()
    g["start"] = np.where(g["first"] < 1200, 0.0, g["first"])
    g["end"] = np.where(g["last"] > 4500, g.match_id.map(end), g["last"])
    g["minutes"] = ((g.end - g.start) / 60).clip(lower=0)
    return g.drop(columns=["first", "last"])


def prior_strength(ev: pd.DataFrame) -> pd.DataFrame:
    """Non-penalty shot difference per match over a team's previous 34 league matches, known before kick-off."""
    sh = shot_table(ev)
    n_ = sh[sh.q_penalty != 1].groupby(["match_id", "team_id"]).size()
    tm = ev[["season", "match_id", "team_id", "opp_id"]].drop_duplicates(["match_id", "team_id"]).copy()
    k = pd.MultiIndex.from_frame
    tm["d"] = (n_.reindex(k(tm[["match_id", "team_id"]])).fillna(0).values
               - n_.reindex(k(tm[["match_id", "opp_id"]])).fillna(0).values)
    tm = tm.sort_values("match_id")                    # match_id starts with the ISO date
    prev = tm.groupby("team_id").d.transform(lambda x: x.shift().rolling(34, min_periods=1).sum())
    n = tm.groupby("team_id").cumcount().clip(upper=34)
    tm["strength"] = (prev.fillna(0) / (n + 6))        # shrunk to 0 when little history
    return tm[["match_id", "team_id", "strength"]]


def build(ev: pd.DataFrame) -> pd.DataFrame:
    # context from the event before the ball, and how long the opponent has had it
    prv = ev.groupby(["match_id", "period"])[["type_id", "team_id", "x", "t"]].shift()
    ev = ev.assign(prev_same=(prv.team_id == ev.team_id).astype("int8"), prev_gap=(ev.t - prv.t).clip(0, 30).fillna(30),
                   prev_x=np.where(prv.team_id == ev.team_id, prv.x, 100 - prv.x))
    # score before the ball
    goal = (ev.type_id == 16)
    scorer = np.where(ev.q_own_goal == 1, ev.opp_id, ev.team_id)
    first = ev.groupby("match_id").team_id.transform("first")
    g1 = pd.Series((goal & (scorer == first)).astype(int)).groupby(ev.match_id).cumsum() - (goal & (scorer == first))
    g2 = pd.Series((goal & (scorer != first)).astype(int)).groupby(ev.match_id).cumsum() - (goal & (scorer != first))
    ev["opp_lead"] = np.where(ev.team_id == first, g1 - g2, g2 - g1)      # lead of the team on the ball

    s = ev[ev.type_id.isin(STATE)].copy()
    is_pass = s.type_id.isin([1, 2]) & s.end_x.notna()
    dx, dy = (s.end_x - s.x) * 1.05, (s.end_y - s.y) * 0.68
    s["dir_known"] = (is_pass & (np.hypot(dx, dy) > 1)).astype("int8")
    ang = np.arctan2(dy, dx).where(s.dir_known == 1)
    gx, gy = (100 - s.x) * 1.05, (50 - s.y) * 0.68
    s["o_dist"] = np.hypot(gx, gy)
    s["o_width"] = (s.y - 50).abs() * 0.68
    # direction only: angle off the line to goal, and how far from the goal centre that line passes
    off = np.arctan2(gy, gx) - ang
    s["aim_off"] = np.abs(np.arctan2(np.sin(off), np.cos(off)))
    s["aim_miss"] = np.where(s.aim_off < np.pi / 2, s.o_dist * np.sin(s.aim_off), s.o_dist)
    s.loc[s.dir_known == 0, "aim_miss"] = np.nan
    s["forward"] = np.cos(ang)
    # Opta's through-ball tag (q_through) is not used anywhere: it appears to depend on what happened next (docs/decisions.md)
    s["origin"] = np.select(
        [(s.q_corner_taken == 1) | (s.q_fk_taken == 1), s.q_throwin == 1, s.q_pullback == 1, s.q_cross == 1,
         (s.x < CFG["eligibility"]["final_third_x"]) & is_pass, s.type_id == 3, s.type_id == 61],
        ORIGINS[:-1], default="other")
    # eligibility: any ball from the final third, or a forward pass from deeper aimed towards the box
    sent = (s.q_chipped == 1) | (s.q_launch == 1) | (s.q_fk_taken == 1)
    deep = is_pass & (s.forward > 0.5) & (s.aim_miss < 30) & (sent | (s.x >= 40))
    s = s[(s.x >= CFG["eligibility"]["final_third_x"]) | deep]
    sv = ev[ev.type_id.isin(SAVE)][["match_id", "period", "row", "t"]].rename(columns={"row": "v_row", "t": "v_t"})
    s = pd.merge_asof(s.sort_values("row"), sv, left_on="row", right_on="v_row", by=["match_id", "period"],
                      allow_exact_matches=False)
    s = s[~((s.t - s.v_t) <= CFG["eligibility"]["rebound_exclusion_seconds"])]
    # possession age: seconds since the defending team last touched the ball
    tc = ev[ev.type_id.isin(TOUCH)][["match_id", "period", "row", "t", "team_id"]].rename(
        columns={"row": "d_row", "t": "d_t", "team_id": "opp_id"})
    s = pd.merge_asof(s, tc, left_on="row", right_on="d_row", by=["match_id", "period", "opp_id"], allow_exact_matches=False)
    s["poss_age"] = (s.t - s.d_t).clip(0, 60).fillna(60)
    return s.drop(columns=["v_row", "v_t", "d_row", "d_t"])


if __name__ == "__main__":
    ev = load_events()
    sh, mins, resp = shot_table(ev), keeper_minutes(ev), keeper_responses(ev)
    s = build(ev)
    # the keeper on the pitch, assigned from minutes, not from who acted
    sp = mins[["match_id", "team_id", "player_id", "name", "start"]].rename(
        columns={"team_id": "opp_id", "player_id": "gk_id", "name": "gk_name", "start": "sp_start"})
    s = pd.merge_asof(s.sort_values("clock"), sp.sort_values("sp_start"), left_on="clock", right_on="sp_start",
                      by=["match_id", "opp_id"])
    s = s[s.gk_id.notna()].sort_values("row").reset_index(drop=True)
    st = prior_strength(ev)
    s = s.merge(st, on=["match_id", "team_id"]).merge(
        st.rename(columns={"team_id": "opp_id", "strength": "own_strength"}), on=["match_id", "opp_id"])
    s = s.rename(columns={"strength": "att_strength"}).sort_values("row").reset_index(drop=True)
    assert s.row.is_unique
    # treatment labels are attached only now
    s = s.merge(resp, left_on="row", right_on="s_row", how="left").drop(columns="s_row")
    s["took"] = s.response.notna().astype("int8")
    s["response"] = s.response.fillna("no_intervention")
    for h in CFG["horizons"]["sensitivity"]:
        s[f"shot_{h}"] = outcome(s, sh, "team_id", h)
    s["season_n"] = s.season.str[:4].astype(int)
    s = s.rename(columns={"x": "o_x", "end_x": "post_end_x", "end_y": "post_end_y", "length": "post_length"})
    keep = ["season", "season_n", "match_id", "row", "period", "clock", "team_id", "opp_id", "gk_id", "gk_name", "y",
            "origin", "o_x", "o_dist", "o_width", "dir_known", "aim_off", "aim_miss", "forward", "q_chipped", "q_launch",
            "q_headpass", "q_layoff", "q_flickon", "q_inswing", "q_outswing", "q_corner_taken", "q_cross", "prev_same", "prev_gap",
            "prev_x", "poss_age", "opp_lead", "att_strength", "own_strength", "took", "response", "a_type", "act_gk"]
    s = s[keep + [c for c in s if c.startswith(("post_", "shot_"))]]
    s.to_parquet(D / "opportunities.parquet", index=False)
    mins.to_parquet(D / "gk_minutes.parquet", index=False)

    linked = resp[resp.s_row.isin(s.row)]
    print(f"opportunities {len(s):,}  matches {s.match_id.nunique()}  taken {s.took.sum():,} ({s.took.mean():.2%})")
    print(f"keeper actions linked to a ball {len(resp):,}, inside eligibility {len(linked) / len(resp):.1%}")
    print("missed by response\n", (~resp.s_row.isin(s.row)).groupby(resp.response).agg(["mean", "size"]).round(3))
    print("on-pitch keeper = acting keeper", (s.act_gk == s.gk_id)[s.took == 1].mean())
    c = f"shot_{CFG['horizons']['shot_seconds']}"
    print(s.groupby("origin").agg(n=("took", "size"), took=("took", "mean"), shot=(c, "mean")).round(4))
    print(s.groupby("response").agg(n=("took", "size"), shot=(c, "mean")).round(4))
