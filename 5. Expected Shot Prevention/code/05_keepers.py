"""xPrevention 1.2 step 5: keeper scores in xShots.

For each ball inside the overlap region (0.01 <= e <= 0.99):
  prevented  = took * (mu0 - mu1)          xShots the keeper removed, against no intervention
  expected   = e * (mu0 - mb1)             what an average keeper removes on the same ball
  above expected (pae) = prevented - expected = range + choice
  range      = (took - e) * (mu0 - mb1)    going for more or fewer balls than average
  choice     = took * (mb1 - mu1)          picking the better response (claim instead of punch)
Above expected is also split over five types of ball; the five parts add up to the total.
Scores are shrunk to the average keeper by how noisy they are. Uncertainty score = 100 * noise variance /
(noise + true spread); WA tier: high confidence <= 25, medium 26 to 50, low > 50.
"""
from __future__ import annotations

import importlib.util
import json
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("mdl", ROOT / "03_models.py")
M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
D, CFG = M.D, M.CFG
B, MIN = CFG["uncertainty"]["bootstrap_repetitions"], CFG["min_minutes"]
rng = np.random.default_rng(M.SEED)
V10, V11 = ROOT / "previous/1.0", ROOT / "previous/1.1"     # results of older versions, optional: compared only when present

d = M.load()
nu = pd.read_parquet(D / "nuisance.parquet")
d = pd.concat([d, nu[M.TARGETS]], axis=1)
sup = d.e.between(CFG["overlap"]["min_propensity"], CFG["overlap"]["max_propensity"]).values
A = d.took.values
FAM = {o: f for f, oo in M.TAX["family"].items() for o in oo}
d["family"] = d.origin.map(FAM)
pv, ps = (d.mu0 - d.mb1) * sup, (d.mu0 - d.mu1) * sup
d["prevented"], d["exp_prevented"] = A * ps, d.e * pv
d["range"], d["choice"] = (A - d.e) * pv, A * (ps - pv)
d["pae"] = d.prevented - d.exp_prevented
d["faced"] = d.mu0                                     # shot chance of the balls faced, had the keeper left them all
for f in M.TAX["family"]:
    d[f"pae_{f}"] = d.pae * (d.family == f)
d["taken"], d["exp_taken"], d["opps"] = A * sup, d.e * sup, sup.astype(int)
d["unsupported"] = A * ~sup
SUMS = ["prevented", "exp_prevented", "range", "choice", "pae", "faced"] + [f"pae_{f}" for f in M.TAX["family"]] \
    + ["taken", "exp_taken", "opps", "unsupported"]
d[["season", "match_id", "row", "gk_id", "gk_name", "opp_id", "origin", "family", "response", "took", "test", "o_x", "y", "e"] + SUMS[:5]].to_parquet(
    D / "opportunity_scores.parquet", index=False)

mins = pd.read_parquet(D / "gk_minutes.parquet")
g = d.groupby(["match_id", "opp_id", "gk_id"])[SUMS].sum().reset_index().rename(columns={"opp_id": "team_id", "gk_id": "player_id"})
g = mins[mins.minutes > 0].merge(g, on=["match_id", "team_id", "player_id"], how="left").fillna({c: 0 for c in SUMS})
g.to_parquet(D / "gk_match.parquet", index=False)
KEYM = ["pae"] + [f"pae_{f}" for f in M.TAX["family"]]


def table(keys):
    rows = []
    for k, x in g.groupby(keys):
        m = x.minutes.sum()
        r = dict(zip(keys, k)) | dict(name=x.name.mode()[0], team_id=x.team_id.mode()[0], matches=len(x), minutes=m)
        r |= {c: x[c].sum() for c in SUMS} | {f"{c}_p90": x[c].sum() / m * 90 for c in SUMS}
        if m >= 90:
            i = rng.integers(0, len(x), (B, len(x)))
            mm = x.minutes.values[i].sum(1)
            for c in KEYM:
                b = x[c].values[i].sum(1) / mm * 90
                r[f"{c}_p90_lo"], r[f"{c}_p90_hi"], r[f"{c}_se"] = *np.percentile(b, [2.5, 97.5]), b.std()
        rows.append(r)
    return pd.DataFrame(rows)


def shrink(t, c, floor):
    """Empirical Bayes towards the average keeper; true spread estimated on keepers over the minutes floor."""
    q = t[t.minutes >= floor]
    y, v = q[f"{c}_p90"], q[f"{c}_se"] ** 2
    mu = np.average(y, weights=q.minutes)
    tau2 = max(float((y - mu).var() - v.mean()), 1e-9)
    rel = tau2 / (tau2 + t[f"{c}_se"] ** 2)
    t[f"{c}_shrunk"] = mu + rel * (t[f"{c}_p90"] - mu)
    t[f"{c}_uncertainty"] = 100 * (1 - rel)
    t[f"{c}_confidence"] = np.select([t[f"{c}_uncertainty"] <= 25, t[f"{c}_uncertainty"] <= 50], ["high", "medium"], "low")
    return float(np.sqrt(tau2)), float(rel[t.minutes >= floor].mean())


season, career = table(["season", "player_id"]), table(["player_id"])
season["qualified"] = season.minutes >= MIN
rep = {"signal_season": {c: dict(zip(("true_sd_p90", "mean_reliability"), shrink(season, c, MIN))) for c in KEYM},
       "signal_career": {c: dict(zip(("true_sd_p90", "mean_reliability"), shrink(career, c, 9000))) for c in KEYM}}
season.sort_values(["season", "pae_shrunk"], ascending=[True, False]).to_csv(D / "gk_season.csv", index=False)
career.sort_values("pae_shrunk", ascending=False).to_csv(D / "gk_career.csv", index=False)

# ---------------------------------------------------------------- does it repeat, and how does it compare with 1.0 and 1.1
KEY3 = ["match_id", "team_id", "player_id"]
METS = ["pae", "range", "choice", "prevented"] + [f"pae_{f}" for f in M.TAX["family"]]
gg, OLD = g, []
for p, cols in ((V10 / "gk_match_pae.parquet", {"pae": "v10_pae", "range": "v10_range"}),
                (V11 / "gk_match.parquet", {"pae_shot": "v11_pae_shot", "sae_shot": "v11_sae_shot", "pae_xg": "v11_pae_xg"})):
    if not p.exists():
        continue
    OLD += cols.values()
    gg = gg.merge(pd.read_parquet(p, columns=KEY3 + list(cols)).rename(columns=cols), on=KEY3, how="left")
gg = gg.fillna({c: 0 for c in OLD}).sort_values(["player_id", "season", "match_id"])
ALL = METS + OLD
gg["half"] = gg.groupby(["player_id", "season"]).cumcount() % 2
hf = gg.groupby(["player_id", "season", "half"])[ALL + ["minutes"]].sum()
hf = hf[ALL].div(hf.minutes, axis=0).join(hf.minutes).unstack("half")
hf = hf[(hf[("minutes", 0)] >= 450) & (hf[("minutes", 1)] >= 450)]
ss = gg.groupby(["player_id", "season"])[ALL + ["minutes"]].sum().reset_index()
ss = ss[ss.minutes >= MIN]
ss[ALL] = ss[ALL].div(ss.minutes, axis=0) * 90
ss["yr"] = ss.season.str[:4].astype(int)
yy = ss.merge(ss.assign(yr=ss.yr + 1), on=["player_id", "yr"], suffixes=("", "_prev"))
sst = None
if (V10 / "gk_season_strength.csv").exists():
    sst = ss.merge(pd.read_csv(V10 / "gk_season_strength.csv")[["season", "player_id", "team_strength"]], on=["season", "player_id"])
c_ = lambda a, b: float(np.corrcoef(a, b)[0, 1])


def ci(a, b):
    a, b = np.asarray(a), np.asarray(b)
    i = rng.integers(0, len(a), (1000, len(a)))
    return [float(v) for v in np.percentile([np.corrcoef(a[j], b[j])[0, 1] for j in i], [2.5, 97.5])]


rel = pd.DataFrame([dict(metric=m, split_half=c_(hf[(m, 0)], hf[(m, 1)]), split_half_ci=ci(hf[(m, 0)], hf[(m, 1)]),
                         year_to_year=c_(yy[m], yy[m + "_prev"]), year_to_year_ci=ci(yy[m], yy[m + "_prev"]),
                         corr_team_strength=None if sst is None else c_(sst[m], sst.team_strength)) for m in ALL])
rep |= {"split_half_n": len(hf), "year_to_year_n": len(yy), "reliability": rel.to_dict("records"),
        "corr_with_old": {c: c_(ss.pae, ss[c]) for c in OLD},
        "totals": {c: float(d[c].sum()) for c in SUMS},
        "pae_by_season": d.groupby("season").pae.sum().round(1).to_dict()}
json.dump(rep, open(D / "keeper_report.json", "w"), indent=1)
pd.set_option("display.width", 230); pd.set_option("display.max_columns", 30)
print(json.dumps({k: v for k, v in rep.items() if k != "reliability"}, indent=1))
print(rel.drop(columns=["year_to_year_ci"]).round(2).to_string(index=False))
sh = ["name", "minutes", "taken", "exp_taken", "prevented", "exp_prevented", "pae", "pae_p90", "pae_p90_lo", "pae_p90_hi", "pae_shrunk", "pae_confidence"] \
    + [f"pae_{f}" for f in M.TAX["family"]]
print(season[(season.season == "2025-2026") & season.qualified].sort_values("pae_shrunk", ascending=False)[sh].round(2).to_string(index=False))
print(career[career.minutes >= 9000].sort_values("pae_shrunk", ascending=False)[sh].round(2).to_string(index=False))
