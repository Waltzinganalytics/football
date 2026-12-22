"""Leakage and construction tests for the opportunity table (run after 02_opportunities.py)."""
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("opp", ROOT / "02_opportunities.py")
opp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(opp)
TABLE = ROOT / "data/opportunities.parquet"
needs_table = pytest.mark.skipif(not TABLE.exists(), reason="opportunity table not built")


def toy():
    df = pd.DataFrame({"match_id": "m", "period": [1, 1, 2], "team_id": "A", "row": [0, 2, 10], "t": [2990., 3010., 3005.]})
    sh = pd.DataFrame({"match_id": "m", "period": [1, 2, 2], "team_id": "A", "row": [1, 11, 12],
                       "t": [2995., 3006., 3050.]})
    return df, sh


def test_outcome_window_and_period_boundary():
    df, sh = toy()
    assert opp.outcome(df, sh, "team_id", 10).tolist() == [1, 0, 1]   # ball 2 must not see the second-half shot at t=3006


def test_shot_before_the_ball_does_not_count():
    df, sh = toy()
    sh.loc[0, "row"] = -1
    assert opp.outcome(df, sh, "team_id", 10)[0] == 0


@needs_table
def test_post_action_fields_never_reach_the_models():
    spec3 = importlib.util.spec_from_file_location("mdl", ROOT / "03_models.py")
    m = importlib.util.module_from_spec(spec3)
    spec3.loader.exec_module(m)
    banned = ("post_", "shot", "a_type", "act_gk", "took", "response", "gk_", "row")
    assert not [f for f in m.FEATS if f.startswith(banned)]


@needs_table
def test_table_integrity():
    d = pd.read_parquet(TABLE)
    assert d.row.is_unique
    assert (d.act_gk == d.gk_id)[d.took == 1].all()
    assert ((d.response == "no_intervention") == (d.took == 0)).all()
    assert (d.shot_10 >= d.shot_5).all() and (d.shot_15 >= d.shot_10).all()      # longer window, never fewer shots
    assert not [c for c in d if "xg" in c]                                       # 1.2 is xShot only


@needs_table
def test_split_is_by_match():
    f = ROOT / "data/split.csv"
    if not f.exists():
        pytest.skip("split not frozen yet")
    sp = pd.read_csv(f)
    assert sp.match_id.is_unique
    assert abs(sp.test.mean() - .2) < .01


def test_families_cover_every_origin_once():
    import yaml
    t = yaml.safe_load(open(ROOT / "config/taxonomy.yaml"))
    f = [o for v in t["family"].values() for o in v]
    assert sorted(f) == sorted(t["origin"])


def test_keeper_parts_add_up():
    g = pd.read_csv(ROOT / "data/gk_season.csv")
    fam = [c for c in g if c in ("pae_crosses", "pae_set_pieces", "pae_deep_forward_balls", "pae_ground_and_loose")]
    assert len(fam) == 4
    for parts in (fam, ["range", "choice"]):
        assert (g[parts].sum(axis=1) - g.pae).abs().max() < 1e-6
    assert (g.prevented - g.exp_prevented - g.pae).abs().max() < 1e-6


def test_through_ball_tag_is_not_used():
    """Opta's tag leaks the outcome: the same ball must get the same row with and without it"""
    src = (ROOT / "02_opportunities.py").read_text()
    assert "s.q_through" not in src
    m = importlib.util.spec_from_file_location("mdl2", ROOT / "03_models.py"); mdl = importlib.util.module_from_spec(m); m.loader.exec_module(mdl)
    assert not [f for f in mdl.FEATS if "through" in f] and "through_ball" not in mdl.TAX["origin"]
