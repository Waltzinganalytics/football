"""xPrevention 1.2 on IMPECT, step 3 (04_effects.py one folder up): what an intervention changes, with overlap and balance diagnostics.

Primary estimand: the overlap-weighted effect, doubly robust (outcome model plus propensity weights), against
the common reference of no intervention. Prevented = shot chance without the intervention minus with it.
Development and test matches are reported separately. Intervals: 1,000 bootstrap draws of matches.
"""
from __future__ import annotations

import importlib.util
import json
import numpy as np
import pandas as pd
import lightgbm as lgb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("mdl", ROOT / "02_models.py")
M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
D, CFG = M.D, M.CFG
LO, HI = CFG["overlap"]["min_propensity"], CFG["overlap"]["max_propensity"]
B = CFG["uncertainty"]["bootstrap_repetitions"]
RESP = list(M.TAX["response"])
rng = np.random.default_rng(M.SEED)

d = M.load()
nu = pd.read_parquet(D / "nuisance.parquet")
assert (nu.row.values == d.row.values).all()
d = pd.concat([d, nu[M.TARGETS]], axis=1)
d["support"] = d.e.between(LO, HI)
s = d[d.support].copy()
mcode = s.match_id.astype("category").cat.codes.values
nm = mcode.max() + 1
mtest = s.groupby(mcode).test.first().values


def ratio(num, den, which):
    """sum(num)/sum(den) with a match-clustered 95% interval"""
    n, q = np.bincount(mcode, num, nm)[which], np.bincount(mcode, den, nm)[which]
    if q.sum() == 0:
        return dict(est=np.nan, lo=np.nan, hi=np.nan)
    w = rng.multinomial(len(n), np.full(len(n), 1 / len(n)), B)
    b = (w @ n) / np.maximum(w @ q, 1e-12)
    return dict(est=float(n.sum() / q.sum()), lo=float(np.percentile(b, 2.5)), hi=float(np.percentile(b, 97.5)))


A, e = s.took.values.astype(float), s.e.values
h = e * (1 - e)


y, m0, m1 = s[M.Y].values.astype(float), s.mu0.values, s.mb1.values
t = -(h * (m1 - m0) + A * (1 - e) * (y - m1) - (1 - A) * e * (y - m0))
rows = []
groups = [("all", "all", np.ones(len(s), bool))] + [("origin", g, (s.origin == g).values) for g in M.TAX["origin"]] \
    + [("family", g, s.origin.isin(o).values) for g, o in M.TAX["family"].items()] \
    + [("season", g, (s.season == g).values) for g in sorted(s.season.unique())]
for sample, which in (("development", mtest == 0), ("test", mtest == 1), ("all", mtest >= 0)):
    for kind, g, mask in groups:
        if sample != "all" and kind == "season":
            continue
        inn = mask & which[mcode]
        rows.append(dict(sample=sample, by=kind, group=g, n=int(inn.sum()), taken=int(A[inn].sum()), **ratio(t * mask, h * mask, which)))
eff = pd.DataFrame(rows)
eff.to_csv(D / "effects.csv", index=False)

# ---------------------------------------------------------------- by response: effect on the balls that got it
F = M.FEATS
pr = np.zeros((len(s), len(RESP)))
p = dict(objective="multiclass", num_class=len(RESP), num_leaves=15, learning_rate=.05, min_data_in_leaf=100,
         verbosity=-1, seed=M.SEED, bagging_fraction=.8, bagging_freq=1, num_threads=8)
dev, tk, fold = (s.test == 0).values, s.took.values == 1, s.fold.values
for k in list(range(M.K)) + ["test"]:
    tr = dev & tk & (fold != k) if k != "test" else dev & tk
    te = dev & (fold == k) if k != "test" else ~dev
    pr[te] = lgb.train(p, lgb.Dataset(s.loc[tr, F], s.resp_c[tr], categorical_feature=["origin_c"]), 120).predict(s.loc[te, F])
rows = []
for j, r in enumerate(RESP):
    a = (s.response == r).values.astype(float)
    w = np.minimum(e * pr[:, j] / (1 - e), 20)
    w *= (1 - A)
    w *= a.sum() / w.sum()                                            # stabilised
    rows.append(dict(response=r, n=int(a.sum()), ess_controls=float(w.sum() ** 2 / (w ** 2).sum()),
                     **ratio(-(a - w) * (y - m0), a, mtest >= 0)))
re = pd.DataFrame(rows)
re.to_csv(D / "effects_by_response.csv", index=False)

# ---------------------------------------------------------------- overlap, balance, horizons
wt = np.where(A == 1, 1 - e, e)
bal = []
for f in [x for x in F if x != "origin_c"]:
    x = s[f].fillna(s[f].median()).values.astype(float)
    sd = np.sqrt((x[A == 1].var() + x[A == 0].var()) / 2) + 1e-9
    m = lambda g, w: np.average(x[g], weights=w[g])
    one = np.ones(len(x))
    bal.append(dict(feature=f, smd_raw=(m(A == 1, one) - m(A == 0, one)) / sd, smd_weighted=(m(A == 1, wt) - m(A == 0, wt)) / sd))
bal = pd.DataFrame(bal)
bal.to_csv(D / "balance.csv", index=False)
ess = lambda w: float(w.sum() ** 2 / (w ** 2).sum())
hz = []
for lo in (.01, .05, .10):
    k = (e >= lo) & (e <= 1 - lo)
    for c in [c for c in s if c.startswith("shot_")]:
        yc = s[c].values
        dff = np.average(yc[k & (A == 1)], weights=wt[k & (A == 1)]) - np.average(yc[k & (A == 0)], weights=wt[k & (A == 0)])
        hz.append(dict(min_propensity=lo, outcome=c, prevented=-dff))
pd.DataFrame(hz).to_csv(D / "sensitivity_horizon_overlap.csv", index=False)
ov = {"n_all": len(d), "n_support": len(s), "taken_all": int(d.took.sum()), "taken_support": int(A.sum()),
      "taken_support_share": float(A.sum() / d.took.sum()), "ess_taken": ess(wt[A == 1]), "ess_controls": ess(wt[A == 0]),
      "max_abs_smd_raw": float(bal.smd_raw.abs().max()), "max_abs_smd_weighted": float(bal.smd_weighted.abs().max()),
      "controls_with_e_above_half": int(((e > .5) & (A == 0)).sum()),
      "e_quantiles_taken": np.quantile(e[A == 1], [.05, .25, .5, .75, .95]).round(3).tolist(),
      "e_quantiles_untouched": np.quantile(e[A == 0], [.05, .25, .5, .75, .95]).round(3).tolist()}
json.dump(ov, open(D / "overlap.json", "w"), indent=1)

pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
print(json.dumps(ov, indent=1))
print(eff[eff.by != "season"].round(4).to_string(index=False))
print(re.round(4).to_string(index=False))
print(bal.reindex(bal.smd_raw.abs().sort_values(ascending=False).index).head(8).round(3).to_string(index=False))
print(pd.DataFrame(hz).pivot(index="outcome", columns="min_propensity", values="prevented").round(4))
