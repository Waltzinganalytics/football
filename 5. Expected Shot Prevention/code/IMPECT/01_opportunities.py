"""xPrevention 1.2 on IMPECT, step 1: match files -> one row per eligible opponent ball.

Same rules as the Opta version (02_opportunities.py one folder up): the balls are chosen before looking at the keeper, and the
model only sees what is known as the ball is played. Where it ended is kept as post_ and never used, because for a ball the
keeper takes that is the spot where it was taken. Also not used: IMPECT's own pass subtype beyond height and cross
(DIAGONAL or SHORT depends on where the ball ended), pass result and receiver, and IMPECT's own values (packing, pxT).

Coordinates: adjCoordinates in metres, the team on the ball attacks towards +x (goal at 52.5, 0).
Output: data/events.parquet, data/opportunities.parquet, data/gk_minutes.parquet
"""
from __future__ import annotations

import json
import os
import re
import numpy as np
import pandas as pd
import yaml
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = ROOT / "data"
CFG = yaml.safe_load(open(ROOT / "config/model.yaml"))
SRC = Path(os.environ.get("IMPECT_ROOT", "impect"))            # "Eredivisie 2024-2025"/*.json
SEASONS = {"2024-2025": "Eredivisie 2024-2025", "2025-2026": "Eredivisie 2025-2026"}
REGULAR = 306                                   # league matches; play-off matches come after these and are left out
PASSES = ["PASS", "CORNER", "FREE_KICK", "THROW_IN", "GOAL_KICK"]
TOUCH = PASSES + ["RECEPTION", "DRIBBLE", "LOOSE_BALL_REGAIN", "CLEARANCE", "INTERCEPTION", "BLOCK", "GK_CATCH", "GK_SAVE", "GROUND_DUEL", "SHOT"]
THIRD, LOOKBACK = 17.5, 8.0                     # final third starts 17.5 m past halfway
CLOCK = re.compile(r"(\d+):([\d.]+)(?:\s*\(\+(\d+):([\d.]+)\))?")


def seconds(s):
    m, x, em, ex = CLOCK.match(s).groups()
    return int(m) * 60 + float(x) + (int(em) * 60 + float(ex) if em else 0)


def read(job):
    season, f = job
    mid = f.stem.rsplit("_", 1)[1]
    out = []
    for i, e in enumerate(json.load(open(f))):
        p, a, b = e.get("player") or {}, (e.get("start") or {}).get("adjCoordinates") or {}, (e.get("end") or {}).get("adjCoordinates") or {}
        out.append((season, f.stem[:10], mid, i, e["periodId"], seconds(e["gameTime"]["gameTime"]), e["squadId"], p.get("id"), p.get("name"),
                    p.get("position") == "GOALKEEPER", e["actionType"], e["action"], e["phase"], a.get("x"), a.get("y"), b.get("x"), b.get("y"),
                    e.get("pressure"), e.get("opponents"), e.get("previousPassHeight"), e.get("bodyPart"), e.get("result")))
    return out


COLS = ["season", "date", "match_id", "idx", "period", "t", "team_id", "player_id", "player_name", "is_gk", "type", "action", "phase", "x", "y",
        "end_x", "end_y", "pressure", "opponents", "height", "body", "result"]


def load_events():
    jobs = []
    for s, folder in SEASONS.items():
        fs = sorted((SRC / folder).glob("*.json"))
        jobs += [(s, f) for f in fs[:REGULAR]]          # file names start with the ISO date
        print(s, len(fs), "files, dropped as play-offs:", [f.stem for f in fs[REGULAR:]])
    with Pool(8) as p:
        ev = pd.DataFrame([r for m in p.imap(read, jobs, chunksize=8) for r in m], columns=COLS)
    ev = ev.sort_values(["date", "match_id", "idx"], kind="stable").reset_index(drop=True)
    ev["row"] = np.arange(len(ev))
    teams = ev[ev.team_id.notna()].groupby("match_id").team_id.unique()
    assert (teams.str.len() == 2).all()
    pair = {(m, a): b for m, (x, y) in teams.items() for a, b in ((x, y), (y, x))}
    ev["opp_id"] = [pair.get(k) for k in zip(ev.match_id, ev.team_id)]
    return ev


def shot_table(ev):
    sh = ev[ev.type == "SHOT"][["match_id", "team_id", "row", "period", "t", "action"]].copy()
    fo = ev[ev.type == "FOUL"][["match_id", "period", "opp_id", "row", "t"]].rename(columns={"opp_id": "team_id", "row": "f_row", "t": "f_t"})
    sh = pd.merge_asof(sh, fo, left_on="row", right_on="f_row", by=["match_id", "period", "team_id"], allow_exact_matches=False)
    won = (sh.action == "PENALTY_KICK") & (sh.t - sh.f_t <= CFG["horizons"]["penalty_lookback_seconds"])
    sh.loc[won, "row"], sh.loc[won, "t"] = sh.f_row[won], sh.f_t[won]      # a penalty is dated to its foul
    return sh.astype({"row": int}).sort_values("row")


def outcome(df, sh, sec):
    out = np.zeros(len(df), "int8")
    G = {k: (g.row.values, np.maximum.accumulate(g.t.values)) for k, g in sh.groupby(["match_id", "period", "team_id"])}
    for k, ix in df.groupby(["match_id", "period", "team_id"]).indices.items():
        if k in G:
            r, t = G[k]
            out[ix] = np.searchsorted(t, df.t.values[ix] + sec, side="right") > np.searchsorted(r, df.row.values[ix], side="right")
    return out


def responses(ev):
    """Keeper actions tied to the opponent ball they answer: within 8 s, no team-mate touch and no shot in between."""
    nx = ev[["match_id", "player_id", "type"]].shift(-1)
    clear = (nx.type == "CLEARANCE") & (nx.player_id == ev.player_id) & (nx.match_id == ev.match_id)
    a = ev.assign(clear=clear)[ev.is_gk & ev.type.isin(["GK_CATCH", "GK_SAVE", "LOOSE_BALL_REGAIN", "INTERCEPTION", "GROUND_DUEL", "CLEARANCE"])]
    a = a[["match_id", "period", "row", "t", "team_id", "opp_id", "player_id", "type", "height", "clear", "x", "y"]]
    key = dict(left_on="row", allow_exact_matches=False)
    by = ["match_id", "period"]
    p = ev[ev.type.isin(PASSES + ["DRIBBLE"])][by + ["row", "t", "team_id"]].rename(columns={"row": "s_row", "t": "s_t", "team_id": "s_team"})
    o = ev[ev.type.isin(TOUCH)][by + ["row", "team_id"]].rename(columns={"row": "o_row", "team_id": "o_team"})
    v = ev[ev.type == "SHOT"][by + ["row", "t"]].rename(columns={"row": "v_row", "t": "v_t"})
    a = pd.merge_asof(a, p, right_on="s_row", by=by, **key)
    a = pd.merge_asof(a, o, right_on="o_row", by=by, **key)
    a = pd.merge_asof(a, v, right_on="v_row", by=by, **key)
    ok = (a.s_team == a.opp_id) & (a.t - a.s_t <= LOOKBACK) & ~((a.o_row > a.s_row) & (a.o_team == a.team_id)) \
        & ~((a.v_row > a.s_row) | (a.t - a.v_t <= CFG["eligibility"]["rebound_exclusion_seconds"]))
    a = a[ok].drop_duplicates("s_row")
    a["response"] = np.select([(a.type == "GK_CATCH") & (a.height == "HIGH"), a.type == "GK_CATCH", a.type == "GK_SAVE",
                               (a.type == "LOOSE_BALL_REGAIN") & a.clear, a.type == "LOOSE_BALL_REGAIN"],
                              ["catch_high", "catch_low", "punch_or_parry", "regain_and_clear", "regain"], "other_intervention")
    return a.rename(columns={"player_id": "act_gk", "x": "post_ax", "y": "post_ay", "type": "a_type"})[
        ["s_row", "a_type", "response", "act_gk", "post_ax", "post_ay"]].astype({"s_row": int})


def keeper_minutes(ev):
    c = ev.assign(clock=ev.t + (ev.period == 2) * 0.0)
    end = c.groupby("match_id").clock.max().clip(lower=5400)
    g = c[c.is_gk].groupby(["season", "match_id", "team_id", "player_id"]).agg(name=("player_name", "last"), first=("clock", "min"), last=("clock", "max")).reset_index()
    g["start"] = np.where(g["first"] < 1200, 0.0, g["first"])
    g["end"] = np.where(g["last"] > 4500, g.match_id.map(end), g["last"])
    g["minutes"] = ((g.end - g.start) / 60).clip(lower=0)
    return g.drop(columns=["first", "last"])


def strength(ev):
    sh = ev[(ev.type == "SHOT") & (ev.action != "PENALTY_KICK")].groupby(["match_id", "team_id"]).size()
    tm = ev[ev.team_id.notna()][["date", "match_id", "team_id", "opp_id"]].drop_duplicates(["match_id", "team_id"]).sort_values(["date", "match_id"])
    k = pd.MultiIndex.from_frame
    tm["d"] = sh.reindex(k(tm[["match_id", "team_id"]])).fillna(0).values - sh.reindex(k(tm[["match_id", "opp_id"]])).fillna(0).values
    prev = tm.groupby("team_id").d.transform(lambda x: x.shift().rolling(34, min_periods=1).sum())
    tm["strength"] = prev.fillna(0) / (tm.groupby("team_id").cumcount().clip(upper=34) + 6)
    return tm[["match_id", "team_id", "strength"]]


def build(ev):
    prv = ev.groupby(["match_id", "period"])[["team_id", "x", "t"]].shift()
    same = prv.team_id == ev.team_id
    ev = ev.assign(prev_same=same.astype("int8"), prev_gap=(ev.t - prv.t).clip(0, 30).fillna(30), prev_x=np.where(same, prv.x, -prv.x))
    # height of the last pass before this one, carried from the reception or regain that started the touch
    ev["in_height"] = ev.height.where(ev.type.isin(["RECEPTION", "LOOSE_BALL_REGAIN", "INTERCEPTION"])).groupby([ev.match_id, ev.period]).ffill(limit=2).map({"LOW": 0, "HIGH": 1})
    scorer = np.where(ev.type == "OWN_GOAL", ev.opp_id, ev.team_id)
    first, g = ev.groupby("match_id").opp_id.transform("first"), ev.type.isin(["GOAL", "OWN_GOAL"])
    a, b = (g & (scorer == first)).astype(int), (g & (scorer != first)).astype(int)
    a, b = a.groupby(ev.match_id).cumsum() - a, b.groupby(ev.match_id).cumsum() - b
    ev["opp_lead"] = np.where(ev.team_id == first, a - b, b - a)
    s = ev[ev.type.isin(PASSES + ["DRIBBLE"]) & ev.x.notna()].copy()
    is_pass = (s.type != "DRIBBLE") & s.end_x.notna()
    dx, dy = s.end_x - s.x, s.end_y - s.y
    s["dir_known"] = (is_pass & (np.hypot(dx, dy) > 1)).astype("int8")
    ang = np.arctan2(dy, dx).where(s.dir_known == 1)
    gx, gy = 52.5 - s.x, -s.y
    s["o_dist"], s["o_width"] = np.hypot(gx, gy), s.y.abs()
    off = np.arctan2(gy, gx) - ang
    s["aim_off"] = np.abs(np.arctan2(np.sin(off), np.cos(off)))
    s["aim_miss"] = np.where(s.aim_off < np.pi / 2, s.o_dist * np.sin(s.aim_off), s.o_dist)
    s.loc[s.dir_known == 0, "aim_miss"] = np.nan
    s["forward"] = np.cos(ang)
    s["high"] = s.action.isin(["CHIPPED_PASS", "DIAGONAL_PASS", "SHORT_AERIAL_PASS", "HIGH_CROSS"]).astype("int8")
    s["header"] = ((s.action == "HEADER") | (s.body == "HEAD")).astype("int8")
    s["low_cross"] = (s.action == "LOW_CROSS").astype("int8")
    s["transition"] = (s.phase == "ATTACKING_TRANSITION").astype("int8")
    s["second_ball"] = (s.phase == "SECOND_BALL").astype("int8")
    s["origin"] = np.select([s.type == "CORNER", s.type == "FREE_KICK", s.type == "THROW_IN", s.action.isin(["HIGH_CROSS", "LOW_CROSS"]),
                             (s.x < THIRD) & is_pass, s.type == "DRIBBLE"],
                            ["corner", "free_kick", "throw_in", "cross", "deep_forward_ball", "carry"], "other")
    deep = is_pass & (s.forward > .5) & (s.aim_miss < 30) & ((s.high == 1) | s.type.isin(["FREE_KICK", "GOAL_KICK"]) | (s.x >= -10.5))
    s = s[(s.x >= THIRD) | deep]
    by = ["match_id", "period"]
    v = ev[ev.type == "SHOT"][by + ["row", "t"]].rename(columns={"row": "v_row", "t": "v_t"})
    s = pd.merge_asof(s, v, left_on="row", right_on="v_row", by=by, allow_exact_matches=False)
    s = s[~(s.t - s.v_t <= CFG["eligibility"]["rebound_exclusion_seconds"])]
    tc = ev[ev.type.isin(TOUCH)][by + ["row", "t", "team_id"]].rename(columns={"row": "d_row", "t": "d_t", "team_id": "opp_id"})
    s = pd.merge_asof(s, tc, left_on="row", right_on="d_row", by=by + ["opp_id"], allow_exact_matches=False)
    s["poss_age"] = (s.t - s.d_t).clip(0, 60).fillna(60)
    nv = ev[ev.type == "NO_VIDEO"][by + ["row", "t"]].rename(columns={"row": "n_row", "t": "n_t"})
    s = pd.merge_asof(s, nv, left_on="row", right_on="n_row", by=by, direction="forward")
    s["gap_10"] = ((s.n_t - s.t) <= 10).astype("int8")          # footage missing inside the window; sensitivity check only
    return s


if __name__ == "__main__":
    ev = load_events()
    ev.to_parquet(D / "events.parquet", index=False)
    sh, mins, resp, st = shot_table(ev), keeper_minutes(ev), responses(ev), strength(ev)
    s = build(ev)
    sp = mins[["match_id", "team_id", "player_id", "name", "start"]].rename(columns={"team_id": "opp_id", "player_id": "gk_id", "name": "gk_name"})
    s = pd.merge_asof(s.sort_values("t"), sp.sort_values("start"), left_on="t", right_on="start", by=["match_id", "opp_id"])
    s = s[s.gk_id.notna()].sort_values("row").reset_index(drop=True)
    s = s.merge(st.rename(columns={"strength": "att_strength"}), on=["match_id", "team_id"]) \
         .merge(st.rename(columns={"team_id": "opp_id", "strength": "own_strength"}), on=["match_id", "opp_id"]).sort_values("row").reset_index(drop=True)
    s = s.merge(resp, left_on="row", right_on="s_row", how="left").drop(columns="s_row")
    s["took"] = s.response.notna().astype("int8")
    s["response"] = s.response.fillna("no_intervention")
    for h in CFG["horizons"]["sensitivity"]:
        s[f"shot_{h}"] = outcome(s, sh, h)
    s["season_n"] = s.season.str[:4].astype(int)
    s = s.rename(columns={"x": "o_x", "t": "clock", "end_x": "post_end_x", "end_y": "post_end_y"})
    keep = ["season", "season_n", "date", "match_id", "row", "period", "clock", "team_id", "opp_id", "player_name", "gk_id", "gk_name", "type", "action", "origin", "o_x", "y",
            "o_dist", "o_width", "dir_known", "aim_off", "aim_miss", "forward", "high", "header", "low_cross", "transition", "second_ball", "pressure", "opponents",
            "in_height", "prev_same", "prev_gap", "prev_x", "poss_age", "opp_lead", "att_strength", "own_strength", "gap_10", "took", "response", "a_type", "act_gk"]
    s = s[keep + [c for c in s if c.startswith(("post_", "shot_"))]]
    s.to_parquet(D / "opportunities.parquet", index=False)
    mins.to_parquet(D / "gk_minutes.parquet", index=False)
    print(f"balls {len(s):,}  matches {s.match_id.nunique()}  taken {s.took.sum():,} ({s.took.mean():.2%})")
    print("keeper actions linked", len(resp), "inside eligibility", round(resp.s_row.isin(s.row).mean(), 3))
    print("on-pitch keeper = acting keeper", (s.act_gk == s.gk_id)[s.took == 1].mean())
    print(s.groupby("origin").agg(n=("took", "size"), took=("took", "mean"), taken=("took", "sum"), shot=("shot_10", "mean"), gap=("gap_10", "mean")).round(4))
    print(s.groupby("response").agg(n=("took", "size"), shot=("shot_10", "mean"), gap=("gap_10", "mean")).round(4))
    print(mins.groupby("season").agg(m=("match_id", "nunique"), k=("player_id", "nunique"), min=("minutes", "sum")), "names missing", mins.name.isna().sum())
