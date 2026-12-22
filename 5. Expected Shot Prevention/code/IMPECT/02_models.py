"""xPrevention 1.2 on IMPECT, step 2 (03_models.py one folder up, with the IMPECT features): xShot models, cross-fitted by match.

  e     P(keeper intervenes | X)
  mu0   P(opponent shot within 10 s | X, no intervention)          the common reference, untouched balls only
  mu1   P(opponent shot within 10 s | X, intervention, response)   balls the keeper took
  mb1   P(opponent shot within 10 s | X, intervention)             same, response unknown

20% of matches are frozen as a test set before anything is fitted. In the other 80%, five folds by match:
every prediction for a development ball comes from a model that never saw its match. Test balls are
predicted by a model fitted on all development matches. Model and calibrator are chosen on development folds.

  python 02_models.py split | <target> [threads] | combine
"""
from __future__ import annotations

import json
import sys
import numpy as np
import pandas as pd
import lightgbm as lgb
import yaml
from pathlib import Path
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
D = ROOT / "data"
CFG = yaml.safe_load(open(ROOT / "config/model.yaml"))
TAX = yaml.safe_load(open(ROOT / "config/taxonomy.yaml"))
SEED, K = CFG["random_seed"], CFG["split"]["cross_validation_folds"]
Y = f"shot_{CFG['horizons']['shot_seconds']}"
FEATS = ["origin_c", "o_x", "y", "o_dist", "o_width", "dir_known", "aim_off", "aim_miss", "forward", "high", "header", "low_cross", "transition",
         "second_ball", "pressure", "opponents", "in_height", "prev_same", "prev_gap", "prev_x", "poss_age", "opp_lead", "clock", "period",
         "att_strength", "own_strength", "season_n"]
TARGETS = ["e", "mu0", "mu1", "mb1"]


def load() -> pd.DataFrame:
    d = pd.read_parquet(D / "opportunities.parquet")
    d["origin_c"] = pd.Categorical(d.origin, TAX["origin"]).codes
    d["resp_c"] = pd.Categorical(d.response, list(TAX["response"])).codes
    return d.merge(pd.read_csv(D / "split.csv", dtype={"match_id": str}), on="match_id").sort_values("row").reset_index(drop=True)


def spec(target: str, d: pd.DataFrame):
    """rows used for fitting, label, features"""
    if target == "e":
        return np.ones(len(d), bool), d.took.values.astype(float), FEATS
    use = (d.took == (0 if target == "mu0" else 1)).values
    return use, d[Y].values.astype(float), FEATS + (["resp_c"] if target == "mu1" else [])


class Lgbm:
    def __init__(self, big, threads):
        self.p = dict(objective="cross_entropy", verbosity=-1, num_threads=threads, seed=SEED, bagging_freq=1,
                      bagging_fraction=.8, feature_fraction=.8, max_bin=127, learning_rate=.05 if big else .03,
                      num_leaves=63 if big else 7, min_data_in_leaf=300 if big else 150, lambda_l2=5)
        self.n = 300 if big else 250

    def fit(self, X, y):
        cat = [c for c in ("origin_c", "resp_c") if c in X]
        self.m = lgb.train(self.p, lgb.Dataset(X, y, categorical_feature=cat), self.n)
        return self

    def predict(self, X):
        return self.m.predict(X)


class Logit:
    """Regularised logistic regression; a fractional label enters as a weighted pair of rows."""
    def _x(self, X, fit=False):
        Z = X.drop(columns=[c for c in ("origin_c", "resp_c") if c in X]).fillna(0).astype("float32")
        for c in ("o_dist", "aim_miss", "poss_age", "prev_gap"):
            Z[c + "_l"] = np.log1p(Z[c])
        for c, n in (("origin_c", len(TAX["origin"])), ("resp_c", len(TAX["response"]))):
            if c in X:
                for j in range(1, n):
                    Z[f"{c}{j}"] = (X[c] == j).astype("float32")
        if fit:
            self.s = StandardScaler().fit(Z)
        return self.s.transform(Z)

    def fit(self, X, y):
        Z = self._x(X, True)
        b = set(np.unique(y)) <= {0., 1.}
        self.m = LogisticRegression(C=.5, max_iter=200, tol=1e-3)
        if b:
            self.m.fit(Z, y)
        else:
            self.m.fit(np.r_[Z, Z], np.r_[np.ones(len(y)), np.zeros(len(y))], sample_weight=np.r_[y, 1 - y])
        return self

    def predict(self, X):
        return self.m.predict_proba(self._x(X))[:, 1]


def logloss(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))


def fit_cal(kind, p, y):
    if kind == "none":
        return lambda q: q
    if kind == "isotonic":
        m = IsotonicRegression(out_of_bounds="clip", y_min=1e-6).fit(p, y)
        return m.predict
    m = LogisticRegression(C=1e6)
    m.fit(np.r_[lg(p), lg(p)][:, None], np.r_[np.ones(len(y)), np.zeros(len(y))], sample_weight=np.r_[y, 1 - y])
    return lambda q: m.predict_proba(lg(q)[:, None])[:, 1]


def metrics(y, p):
    b = (y > 0).astype(int)
    binary = set(np.unique(y)) <= {0., 1.}
    q = pd.qcut(p, 10, labels=False, duplicates="drop")
    g = pd.DataFrame({"q": q, "p": p, "y": y}).groupby("q").agg(p=("p", "mean"), y=("y", "mean"), n=("y", "size"))
    m = LogisticRegression(C=1e6).fit(np.r_[lg(p), lg(p)][:, None], np.r_[np.ones(len(y)), np.zeros(len(y))],
                                      sample_weight=np.r_[y, 1 - y])
    r = {"n": len(y), "mean_obs": float(y.mean()), "mean_pred": float(p.mean()), "log_loss": logloss(y, p),
         "brier": float(np.mean((y - p) ** 2)), "ece": float((g.n * (g.p - g.y).abs()).sum() / g.n.sum()),
         "cal_intercept": float(m.intercept_[0]), "cal_slope": float(m.coef_[0, 0]),
         "reliability": {"pred": g.p.round(5).tolist(), "obs": g.y.round(5).tolist()}}
    if binary:
        r.update(roc_auc=float(roc_auc_score(b, p)), pr_auc=float(average_precision_score(b, p)))
    return r


def run(target: str, threads: int):
    d = load()
    use, y, F = spec(target, d)
    dev, X = (d.test == 0).values, d[F]
    big = target in ("e", "mu0")
    makers = {"lightgbm": lambda: Lgbm(big, threads), "logistic": Logit}
    oof = {n: np.full(len(d), np.nan) for n in makers}
    for k in range(K):
        tr, te = dev & use & (d.fold != k).values, dev & (d.fold == k).values
        for n, mk in makers.items():
            oof[n][te] = mk().fit(X[tr], y[tr]).predict(X[te])
    ev = dev & use                                   # score only where the label belongs to this arm
    cv = {n: logloss(y[ev], p[ev]) for n, p in oof.items()}
    best = min(cv, key=cv.get)
    p = oof[best]
    # calibrator chosen with the same folds, each fold calibrated by the other four
    cc, scores = {}, {}
    for kind in CFG["models"]["calibration"]:
        z = np.full(len(d), np.nan)
        for k in range(K):
            f = fit_cal(kind, p[ev & (d.fold != k).values], y[ev & (d.fold != k).values])
            te = dev & (d.fold == k).values
            z[te] = f(p[te])
        cc[kind], scores[kind] = z, logloss(y[ev], z[ev])
    cal = min(scores, key=scores.get)
    out = cc[cal].copy()
    final = makers[best]().fit(X[ev], y[ev])
    out[~dev] = fit_cal(cal, p[ev], y[ev])(final.predict(X[~dev]))
    te = ~dev & use
    rep = {"target": target, "model": best, "calibration": cal, "cv_log_loss": cv, "cal_log_loss": scores,
           "null_log_loss": logloss(y[ev], np.full(ev.sum(), y[ev].mean())),
           "development": metrics(y[ev], out[ev]), "test": metrics(y[te], out[te])}
    if best == "lightgbm":
        imp = pd.Series(final.m.feature_importance("gain"), F)
        rep["importance"] = (imp / imp.sum()).sort_values(ascending=False).head(12).round(4).to_dict()
    (D / "models").mkdir(exist_ok=True)
    np.save(D / f"models/{target}.npy", out)
    json.dump(rep, open(D / f"models/{target}.json", "w"), indent=1)
    t = rep["test"]
    print(f"{target:13s} {best:8s} {cal:8s} cv {cv[best]:.5f} null {rep['null_log_loss']:.5f} | test ll {t['log_loss']:.5f} "
          f"auc {t.get('roc_auc', float('nan')):.3f} slope {t['cal_slope']:.2f} obs {t['mean_obs']:.4f} pred {t['mean_pred']:.4f}",
          flush=True)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "split":
        m = np.sort(pd.read_parquet(D / "opportunities.parquet", columns=["match_id"]).match_id.unique())
        assert not (D / "split.csv").exists(), "split is frozen"
        rng = np.random.default_rng(SEED)
        o = rng.permutation(len(m))
        test = np.zeros(len(m), int)
        test[o[:round(len(m) * CFG["split"]["test_fraction"])]] = 1
        pd.DataFrame({"match_id": m, "test": test, "fold": rng.integers(0, K, len(m))}).to_csv(D / "split.csv", index=False)
        print(len(m), "matches,", test.sum(), "test")
    elif a == "combine":
        d = load()
        r = d[["row", "test", "fold"]].copy()
        for t in TARGETS:
            r[t] = np.load(D / f"models/{t}.npy")
        r.to_parquet(D / "nuisance.parquet", index=False)
        json.dump({t: json.load(open(D / f"models/{t}.json")) for t in TARGETS}, open(D / "model_report.json", "w"), indent=1)
        print("combined", r.shape)
    else:
        run(a, int(sys.argv[2]) if len(sys.argv) > 2 else 3)
