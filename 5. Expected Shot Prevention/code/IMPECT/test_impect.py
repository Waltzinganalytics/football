import importlib.util
import numpy as np
import pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("m", R / "02_models.py"); M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
o, sc = pd.read_parquet(R / "data/opportunities.parquet"), pd.read_parquet(R / "data/opportunity_scores.parquet")


def test_no_leakage():
    assert not [f for f in M.FEATS if f.startswith(("post_", "shot_", "act", "gap")) or f in ("took", "response", "action", "result")]


def test_split_by_match():
    sp = pd.read_csv(R / "data/split.csv")
    assert sp.match_id.is_unique and set(o.match_id) == set(sp.match_id.astype(str)) and o.groupby("season").match_id.nunique().eq(306).all()


def test_scores_add_up():
    assert np.allclose(sc.pae, sc.prevented - sc.exp_prevented) and np.allclose(sc.pae, sc.range + sc.choice)
    g = pd.read_parquet(R / "data/gk_match.parquet")
    assert np.allclose(g.pae, g[["pae_crosses", "pae_set_pieces", "pae_deep_forward_balls", "pae_ground_and_loose"]].sum(axis=1))
    assert abs(sc.took.mean() - o.took.mean()) < 1e-12 and np.allclose(sc.prevented[sc.took == 0], 0)


def test_windows_and_clock():
    assert (o.shot_5 <= o.shot_10).all() and (o.shot_10 <= o.shot_15).all()
    assert np.isclose(_c("90:00.0000 (+12:04.6810)"), 90 * 60 + 12 * 60 + 4.681) and np.isclose(_c("01:53.7349"), 113.7349)


def _c(t):
    p = importlib.util.spec_from_file_location("p", R / "01_opportunities.py"); m = importlib.util.module_from_spec(p); p.loader.exec_module(m)
    return m.seconds(t)
