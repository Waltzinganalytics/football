"""xPrevention 1.2 step 3b: does each category need its own model, or does one shared model do better?

For every category and every target (e, mu0, mu1, mb1) a model is fitted on that category's balls only, with the
same folds, features and calibration choices as the shared model. The choice is made on development folds;
the frozen test matches are only reported.

  python 03b_category_models.py <category> [threads] | compare
"""
from __future__ import annotations

import importlib.util
import json
import sys
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("mdl", ROOT / "03_models.py")
M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
D, OUT = M.D, M.D / "models" / "category"
FAMILY = M.TAX["family"]


def own_model(d: pd.DataFrame, target: str, threads: int):
    """calibrated out-of-fold predictions for development balls, held-out predictions for test balls"""
    use, y, F = M.spec(target, d)
    dev, X, fold = (d.test == 0).values, d[F], d.fold.values
    ev, big = dev & use, (dev & use).sum() > 50_000
    p = np.full(len(d), np.nan)
    for k in range(M.K):
        tr, te = ev & (fold != k), dev & (fold == k)
        p[te] = M.Lgbm(big, threads).fit(X[tr], y[tr]).predict(X[te])
    cal = {}
    for kind in M.CFG["models"]["calibration"]:
        z = np.full(len(d), np.nan)
        for k in range(M.K):
            te = dev & (fold == k)
            z[te] = M.fit_cal(kind, p[ev & (fold != k)], y[ev & (fold != k)])(p[te])
        cal[kind] = (M.logloss(y[ev], z[ev]), z)
    best = min(cal, key=lambda c: cal[c][0])
    out = cal[best][1].copy()
    out[~dev] = M.fit_cal(best, p[ev], y[ev])(M.Lgbm(big, threads).fit(X[ev], y[ev]).predict(X[~dev]))
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    d = M.load()
    if sys.argv[1] != "compare":
        f = sys.argv[1]
        x = d[d.origin.isin(FAMILY[f])].reset_index(drop=True)
        r = x[["row"]].copy()
        for t in M.TARGETS:
            r[t] = own_model(x, t, int(sys.argv[2]) if len(sys.argv) > 2 else 2)
        r.to_parquet(OUT / f"{f}.parquet", index=False)
        print("fitted", f, len(x), flush=True)
    else:
        nu = pd.read_parquet(D / "nuisance.parquet")
        rng, rows = np.random.default_rng(M.SEED), []
        ll = lambda y, p: -(y * np.log(np.clip(p, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1)))
        for f, oo in FAMILY.items():
            k = d.origin.isin(oo).values
            x, sh, ow = d[k], nu[k], pd.read_parquet(OUT / f"{f}.parquet")
            assert (x.row.values == ow.row.values).all()
            for t in M.TARGETS:
                use, y, _ = M.spec(t, x)
                r = dict(category=f, target=t)
                for name, part in (("dev", (x.test == 0).values & use), ("test", (x.test == 1).values & use)):
                    a, b = ll(y[part], sh[t].values[part]), ll(y[part], ow[t].values[part])
                    m = pd.Series(b - a).groupby(x.match_id.values[part]).agg(["sum", "size"])
                    i = rng.integers(0, len(m), (500, len(m)))
                    bs = m["sum"].values[i].sum(1) / m["size"].values[i].sum(1)
                    r |= {f"{name}_shared": a.mean(), f"{name}_own": b.mean(), f"{name}_gain_pct": 100 * (1 - b.mean() / a.mean()),
                          f"{name}_own_minus_shared_lo": np.percentile(bs, 2.5), f"{name}_own_minus_shared_hi": np.percentile(bs, 97.5)}
                r["choose"] = "own" if r["dev_own_minus_shared_hi"] < 0 else "shared"       # own only if clearly better
                rows.append(r)
        c = pd.DataFrame(rows)
        c.to_csv(D / "category_vs_shared.csv", index=False)
        pd.set_option("display.width", 220)
        print(c[["category", "target", "dev_shared", "dev_own", "dev_gain_pct", "test_shared", "test_own", "test_gain_pct", "choose"]].round(4).to_string(index=False))
