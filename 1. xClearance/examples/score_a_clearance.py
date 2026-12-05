"""Score one clearance with the trained xClearance models.

Takes a typical clearance from the central box zone (median values from all four leagues,
see typical_clearance.json) and sends it to three different landing spots. For each one it
prints the situation forecast (pre), the execution forecast (post) and the execution value
(post - pre).

The league and season are model inputs, so every forecast is averaged over the four leagues
the model was trained on. No single league is singled out.

Run from the repo folder:
    python examples/score_a_clearance.py
"""
import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
MODELS = HERE.parent / "models"
CAT = ["zone", "delivery", "delivery_action", "body", "competition", "season", "lane"]
LEAGUES = {
    "Eredivisie": "Eredivisie 2026-2027",
    "Eerste Divisie": "Eerste Divisie 2026-2027",
    "Belgium First Division A": "Belgium First Division A 2026-2027",
    "Belgium Challenger Pro": "Belgium Challenger Pro League 2026-2027",
}
# pitch in metres, own goal at x = -52.5, +y = defending team's left
BOX_Y, SIX_Y, OWN_THIRD = 20.16, 9.16, -17.5


def lane(y):
    if y > BOX_Y:
        return "Wide L"
    if y > SIX_Y:
        return "HS L"
    if y >= -SIX_Y:
        return "Central"
    if y >= -BOX_Y:
        return "HS R"
    return "Wide R"


def land(row, lx, ly, out_of_play=0.0):
    """Recompute every landing feature for a new landing spot."""
    r = dict(row)
    cx, cy = r["x"], r["y"]
    side = 1.0 if r["clear_y_rel"] * r["y"] >= 0 else -1.0  # side the cross came from
    r.update(
        land_x=lx, land_y=ly,
        land_dist=float(np.hypot(lx + 52.5, ly)),
        length=float(np.hypot(lx - cx, ly - cy)),
        angle=float(np.degrees(np.arctan2(ly - cy, lx - cx))),
        gain_x=lx - cx,
        land_in_own_third=float(lx <= OWN_THIRD),
        land_dist_sideline=34.0 - abs(ly),
        lane=lane(ly),
        out_of_play=out_of_play,
        land_y_rel=ly * side,
        land_switch=float(np.sign(ly) != side),
    )
    r["abs_angle"] = abs(r["angle"])
    return r


def predict(booster, rows):
    feats = booster.feature_name()
    X = pd.DataFrame(rows)[feats]
    cats = dict(zip([f for f in feats if f in CAT], booster.pandas_categorical))
    for c, levels in cats.items():
        X[c] = pd.Categorical(X[c], categories=levels)
    return booster.predict(X)


def averaged(booster, row):
    rows = [dict(row, competition=c, season=s) for c, s in LEAGUES.items()]
    return float(np.mean(predict(booster, rows)))


def main():
    base = json.loads((HERE / "typical_clearance.json").read_text())
    pre_m = lgb.Booster(model_file=str(MODELS / "model_xRelief_pre.txt"))
    post_m = lgb.Booster(model_file=str(MODELS / "model_xRelief_post.txt"))

    pre = averaged(pre_m, base)
    print(f"Situation forecast (pre), same for every landing spot: {pre:.1%}\n")
    spots = {
        "Short, central": (-28.6, 0.0),
        "Long, half-space": (-15.0, 14.0),
        "Long, wide": (-18.0, 26.0),
    }
    print(f"{'Landing spot':<20}{'length':>8}{'post':>8}{'execution':>12}")
    for name, (lx, ly) in spots.items():
        row = land(base, lx, ly)
        post = averaged(post_m, row)
        print(f"{name:<20}{row['length']:>6.0f} m{post:>8.1%}{(post - pre) * 100:>+10.1f} pts")


if __name__ == "__main__":
    main()
