"""The finished model: saved files load, scores are consistent, categories add up."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from xprevention import CATEGORIES, XPrevention, history, D  # noqa: E402


def test_categories_add_up_to_total():
    for f, k in (("season", ["season", "gk_id"]), ("career", ["gk_id"])):
        t = pd.read_csv(D / f"xprevention_{f}.csv")
        for c in ("faced", "taken", "prevented", "expected", "above"):
            w = t.pivot(index=k, columns="category", values=c)
            assert np.allclose(w[CATEGORIES[1:]].sum(axis=1), w.total)


def test_saved_model_scores_raw_balls():
    d = pd.read_parquet(D / "opportunities.parquet")
    d = d[d.season == "2026-2027"]
    s = XPrevention.load().score(d)
    assert len(s) == len(d) and s.above.notna().all() and s.category.notna().all()
    assert (s.prevented[s.took == 0] == 0).all()                       # only an action can prevent
    h = history()[0]
    h = h[h.season == "2026-2027"]
    assert np.corrcoef(s.expected, h.expected)[0, 1] > .95              # close to the out-of-sample history


def test_replacement_version():
    import json
    level = json.load(open(ROOT.parent / "models/model.json"))["prior"]["replacement"]
    assert np.isclose(sum(level[c]["per90"] for c in CATEGORIES[1:]), level["total"]["per90"])
    t = pd.read_csv(D / "xprevention_career.csv")
    assert np.allclose(t.repl, t.above - t.category.map(lambda c: level[c]["per90"]) * t.minutes / 90)
    w = t.pivot(index="gk_id", columns="category", values="repl")
    assert np.allclose(w[CATEGORIES[1:]].sum(axis=1), w.total)
