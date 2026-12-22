"""xPrevention 1.2: the finished model. One total score and one score per type of ball, all in xShots.

    from xprevention import XPrevention
    m = XPrevention.load()
    balls  = m.score(opportunities)            # one row per opponent ball
    table  = m.keepers(balls, minutes)         # one row per keeper and category, "total" included

  python xprevention.py fit                    fit on every match and save to ../models/
  python xprevention.py fit --dev DIR          same without the frozen test matches (used to check the pipeline)
  python xprevention.py history                data/xprevention_season.csv and _career.csv
  python xprevention.py score IN.parquet MINUTES.parquet OUT.csv     new matches

One shared model covers all categories: separate models per category were tested and did worse
(data/category_vs_shared.csv). The categories add up to the total.

History uses predictions from models that never saw the match being scored. The saved model has seen all
of those matches, so use it for new matches only.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import numpy as np
import pandas as pd
import lightgbm as lgb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("mdl", ROOT / "03_models.py")
M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
D, CFG = M.D, M.CFG
FAMILY = M.TAX["family"]
ORIGIN_TO_CAT = {o: f for f, oo in FAMILY.items() for o in oo}
CATEGORIES = ["total"] + list(FAMILY)
RATES = {"total": True, "crosses": True, "set_pieces": True}      # repeat from year to year; the others only describe
LO, HI = CFG["overlap"]["min_propensity"], CFG["overlap"]["max_propensity"]
SUM = ["faced", "taken", "exp_taken", "prevented", "expected", "above"]


def prepare(d: pd.DataFrame) -> pd.DataFrame:
    d = d.reset_index(drop=True).copy()
    d["origin_c"] = pd.Categorical(d.origin, M.TAX["origin"]).codes
    d["resp_c"] = pd.Categorical(d.response, list(M.TAX["response"])).codes
    return d


def values(d: pd.DataFrame, p: dict) -> pd.DataFrame:
    """xShots prevented, expected of an average keeper, and the difference, for each ball"""
    e, mu0, mu1, mb1 = (np.asarray(p[t]) for t in M.TARGETS)
    ok, took = (e >= LO) & (e <= HI), d.took.values
    r = d[["season", "match_id", "row", "opp_id", "gk_id", "gk_name", "origin", "response", "took"]].reset_index(drop=True)
    r["category"] = r.origin.map(ORIGIN_TO_CAT)
    r["faced"], r["taken"], r["exp_taken"] = ok.astype(int), took * ok, e * ok
    r["prevented"], r["expected"] = took * (mu0 - mu1) * ok, e * (mu0 - mb1) * ok
    r["above"] = r.prevented - r.expected
    return r


def replacement_level(balls, minutes, below=900, draws=2000):
    """What a stand-in prevents per 90, against average, per category.
    Stand-in: not the club's most-used keeper that season, and fewer than `below` minutes for the club."""
    rng = np.random.default_rng(M.SEED)
    key = ["match_id", "opp_id", "gk_id"]
    m = minutes[minutes.minutes > 0].rename(columns={"team_id": "opp_id", "player_id": "gk_id"})
    t = m.groupby(["season", "opp_id", "gk_id"]).minutes.sum().rename("club_min").reset_index()
    t["first_choice"] = t.club_min == t.groupby(["season", "opp_id"]).club_min.transform("max")
    m = m.merge(t, on=["season", "opp_id", "gk_id"])
    m = m[~m.first_choice & (m.club_min < below)]
    g = balls.groupby(key + ["category"]).above.sum().unstack("category", fill_value=0)
    g = g.reindex(pd.MultiIndex.from_frame(m[key])).fillna(0).reset_index(drop=True)
    g["total"] = g.sum(axis=1)
    g["n90"], g["gk_id"] = m.minutes.values / 90, m.gk_id.values
    k = g.groupby("gk_id").sum()
    i = rng.integers(0, len(k), (draws, len(k)))                    # whole keepers are resampled
    out = {}
    for c in CATEGORIES:
        b = k[c].values[i].sum(1) / k.n90.values[i].sum(1)
        out[c] = {"per90": float(k[c].sum() / k.n90.sum()), "se": float(b.std()), "lo": float(np.percentile(b, 2.5)),
                  "hi": float(np.percentile(b, 97.5)), "keepers": len(k), "n90": float(k.n90.sum())}
    return out


def against_replacement(t, level):
    """adds total shots prevented above replacement (repl_*) to a keeper table; the interval includes the doubt about the level"""
    n, r, se = t.minutes / 90, t.category.map(lambda c: level[c]["per90"]), t.category.map(lambda c: level[c]["se"])
    t["repl_p90"] = t.above_p90 - r
    t["repl"] = t.repl_p90 * n
    half = 1.96 * n * np.sqrt(t.se ** 2 + se ** 2)
    t["repl_lo"], t["repl_hi"] = t.repl - half, t.repl + half
    return t


class XPrevention:
    def __init__(self, boosters, calibration, prior):
        self.boosters, self.calibration, self.prior = boosters, calibration, prior

    @classmethod
    def fit(cls, dev_only=False, threads=5, prior=None):
        d = M.load()
        if dev_only:
            d = d[d.test == 0].reset_index(drop=True)
        rep = json.load(open(D / "model_report.json"))
        boosters, calibration = {}, {}
        for t in M.TARGETS:
            assert rep[t]["model"] == "lightgbm"
            use, y, F = M.spec(t, d)
            X, big, kind = d[F], t in ("e", "mu0"), rep[t]["calibration"]
            if kind == "isotonic":
                p = np.full(len(d), np.nan)
                for k in range(M.K):
                    tr, te = use & (d.fold != k).values, (d.fold == k).values
                    p[te] = M.Lgbm(big, threads).fit(X[tr], y[tr]).predict(X[te])
                iso = M.IsotonicRegression(out_of_bounds="clip", y_min=1e-6).fit(p[use], y[use])
                calibration[t] = {"x": iso.X_thresholds_.tolist(), "y": iso.y_thresholds_.tolist()}
            elif kind != "none":
                raise NotImplementedError(kind)
            boosters[t] = M.Lgbm(big, threads).fit(X[use], y[use]).m
            print("fitted", t, flush=True)
        return cls(boosters, calibration, prior or {})

    def save(self, folder=ROOT.parent / "models"):
        folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
        for t, b in self.boosters.items():
            b.save_model(str(folder / f"{t}.txt"))
        json.dump({"version": "1.2", "features": M.FEATS, "calibration": self.calibration, "prior": self.prior},
                  open(folder / "model.json", "w"), indent=1)

    @classmethod
    def load(cls, folder=ROOT.parent / "models"):
        j = json.load(open(Path(folder) / "model.json"))
        assert j["features"] == M.FEATS, "saved model was fitted on other features"
        return cls({t: lgb.Booster(model_file=str(Path(folder) / f"{t}.txt")) for t in M.TARGETS}, j["calibration"], j["prior"])

    def predict(self, d):
        d, p = prepare(d), {}
        for t in M.TARGETS:
            q = self.boosters[t].predict(d[M.FEATS + (["resp_c"] if t == "mu1" else [])])
            c = self.calibration.get(t)
            p[t] = np.interp(q, c["x"], c["y"]) if c else q
        return p

    def score(self, d):
        return values(d, self.predict(d))

    def keepers(self, balls, minutes, by=("season", "gk_id"), draws=1000, prior="season"):
        t = keeper_table(balls, minutes, by, draws, self.prior.get(prior))
        return against_replacement(t, self.prior["replacement"]) if "replacement" in self.prior else t


def keeper_table(balls, minutes, by, draws=1000, prior=None):
    """per keeper and category: totals, per 90, 95% interval over matches, and the noise-adjusted score"""
    rng = np.random.default_rng(M.SEED)
    key = ["match_id", "opp_id", "gk_id"]
    g = balls.groupby(key + ["category"])[SUM].sum().unstack("category", fill_value=0)
    base = minutes[minutes.minutes > 0].rename(columns={"team_id": "opp_id", "player_id": "gk_id"}).sort_values(["gk_id", "match_id"])
    g = g.reindex(pd.MultiIndex.from_frame(base[key])).fillna(0)
    out = []
    ix = base.reset_index(drop=True).groupby(list(by)).indices
    for k, i in ix.items():
        b, mi = base.iloc[i], base.minutes.values[i]
        draw = rng.integers(0, len(i), (draws, len(i)))
        md = mi[draw].sum(1)
        for c in CATEGORIES:
            v = {s: (g[s].values[i].sum(1) if c == "total" else g[(s, c)].values[i]) for s in SUM}
            bs = v["above"][draw].sum(1) / md * 90
            out.append(dict(zip(by, k if isinstance(k, tuple) else (k,))) | dict(name=b.name.mode()[0], category=c, matches=len(i), minutes=mi.sum())
                       | {s: x.sum() for s, x in v.items()}
                       | dict(above_p90=v["above"].sum() / mi.sum() * 90, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), se=bs.std()))
    t = pd.DataFrame(out)
    if prior:
        q = t.category.map(lambda c: prior[c]["mean"]), t.category.map(lambda c: prior[c]["true_var"])
        rel = q[1] / (q[1] + t.se ** 2)
        t["adjusted"] = q[0] + rel * (t.above_p90 - q[0])
        t["uncertainty"] = 100 * (1 - rel)
        t["confidence"] = np.select([t.uncertainty <= 25, t.uncertainty <= 50], ["high", "medium"], "low")
        t["use"] = t.category.map(lambda c: "rate" if RATES.get(c) else "describe")
    return t


def learn_prior(t, floor):
    """average and true spread of keepers per category, noise removed"""
    r = {}
    for c, x in t[t.minutes >= floor].groupby("category"):
        mu = np.average(x.above_p90, weights=x.minutes)
        r[c] = {"mean": float(mu), "true_var": max(float((x.above_p90 - mu).var() - (x.se ** 2).mean()), 1e-9)}
    return r


def history():
    d = M.load()
    nu = pd.read_parquet(D / "nuisance.parquet")
    assert (nu.row.values == d.row.values).all()
    return values(d, {t: nu[t].values for t in M.TARGETS}), pd.read_parquet(D / "gk_minutes.parquet")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "history":
        balls, mins = history()
        prior = {"replacement": replacement_level(balls, mins)}
        for name, by, floor in (("season", ("season", "gk_id"), CFG["min_minutes"]), ("career", ("gk_id",), 9000)):
            raw = keeper_table(balls, mins, by)
            prior[name] = learn_prior(raw, floor)
            t = keeper_table(balls, mins, by, prior=prior[name])
            t = against_replacement(t, prior["replacement"])
            t["qualified"] = t.minutes >= floor
            t.to_csv(D / f"xprevention_{name}.csv", index=False)
            print(name, t.shape)
        json.dump(prior, open(D / "keeper_prior.json", "w"), indent=1)
        if (ROOT.parent / "models/model.json").exists():                     # keep the saved model in step, no refit needed
            j = json.load(open(ROOT.parent / "models/model.json"))
            json.dump(j | {"prior": prior}, open(ROOT.parent / "models/model.json", "w"), indent=1)
    elif a == "fit":
        dev = "--dev" in sys.argv
        XPrevention.fit(dev_only=dev, prior=json.load(open(D / "keeper_prior.json"))).save(sys.argv[-1] if dev else ROOT.parent / "models")
    elif a == "score":
        m = XPrevention.load()
        m.keepers(m.score(pd.read_parquet(sys.argv[2])), pd.read_parquet(sys.argv[3])).to_csv(sys.argv[4], index=False)
