"""Playing-style metrics per team per match from IMPECT raw events (same columns as the WA Opta style table).

    python style_build.py "Eredivisie 2025-2026" "Eredivisie 2026-2027"

Definitions (IMPECT adj coords: every team attacks toward +x, pitch 105 x 68, thirds at x = -17.5 / +17.5):
  Long balls        passes of 32 m or more that start in the own half and go forward (dx >= 15 m), count
  Deep circulation  passes starting in the own defensive third during settled possession, count
  Wing play         passes starting in the wide channels (|y| >= 20.16, outside the box width) in the
                    opponent half, count
  Crossing          crosses (IMPECT LOW_CROSS + HIGH_CROSS passes), count
  Field Tilt        team share of all final-third passes in the match, %
  Low Block         share of the team's defensive actions made in its own defensive third, %
  High Press        share of the team's defensive actions made in the attacking third, %
  Counters          possessions won in the own half that reach the final third within 15 s, count
  Set Piece         set-piece restarts taken (corners, free kicks, throw-ins, goal kicks), count
  Verticality       share of passes played forward (end x > start x)
  PPDA              opponent passes in their own 60% of the pitch per defensive action there
  GK Build Up       goalkeeper passes as a share of team passes, %
Added metrics:
  Def line height         mean distance from own goal (m) of centre-backs' defensive actions and ball wins
  Def action height       mean distance from own goal (m) of all the team's defensive actions
  GK height               mean distance from own goal (m) of the goalkeeper's on-ball actions
  GK sweeping             goalkeeper defensive actions (clearances, interceptions, ball wins, blocks) outside
                          his own penalty area, per match
  Pass completion         completed passes / passes, %
  Passes per possession   passes per IMPECT possession sequence
  Tempo                   upfield metres per second in possession sequences lasting 2 s or more
  Progressive passes      completed passes gaining 10 m or more that end in the opponent half, or enter the box
  Progressive carries     carries (IMPECT DRIBBLE) gaining 10 m or more that end in the opponent half
  Switches                completed passes that travel 30 m or more across the pitch
  Box entries             completed passes and carries from outside into the opponent box
  Counterpress            share of open-play ball losses won back within 5 s, %
  Aerial share            team share of the match's aerial duels won, %
  xG per shot             xG / shots
Defensive actions: interceptions, ground duels, fouls, blocks and clearances (PPDA uses interceptions, ground
duels and fouls only, the usual convention).
Extras: possession (pass share), passes, goals, xG (WA IMPECT-trained model), set-piece xG, counter shots.
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("IMPECT_ROOT", "impect_data")
FIX = {"1 FC K ln": "1. FC Köln", "FC Bayern M nchen": "FC Bayern München"}

DEF_TYPES = {"INTERCEPTION", "GROUND_DUEL", "FOUL", "BLOCK", "CLEARANCE"}
PPDA_TYPES = {"INTERCEPTION", "GROUND_DUEL", "FOUL"}
RESTARTS = {"CORNER", "FREE_KICK", "THROW_IN", "GOAL_KICK"}
COLUMNS = ["Long balls", "Deep circulation", "Wing play", "Crossing", "Field Tilt", "Low Block", "High Press",
           "Counters", "Set Piece", "Verticality", "PPDA", "GK Build Up"]
NEW_COLUMNS = ["Def line height", "Def action height", "GK height", "GK sweeping", "Pass completion",
               "Passes per possession", "Tempo", "Progressive passes", "Progressive carries", "Switches",
               "Box entries", "Counterpress", "Aerial share", "xG per shot"]
ALL_METRICS = COLUMNS + NEW_COLUMNS


def xy(e, k):
    c = (e.get(k) or {}).get("adjCoordinates") or {}
    return c.get("x"), c.get("y")


def secs(e):
    return (e.get("gameTime") or {}).get("gameTimeInSec")


def parse_name(path):
    base = os.path.basename(path)[:-5]
    m = re.match(r"(\d{4}-\d{2}-\d{2})_(.+)_vs_(.+)_(\d+)$", base)
    if not m:
        return None
    date, h, a, mid = m.groups()
    h, a = h.replace("_", " "), a.replace("_", " ")
    return date, FIX.get(h, h), FIX.get(a, a), mid


def match_rows(path):
    meta = parse_name(path)
    try:
        ev = json.load(open(path, encoding="utf-8-sig"))
    except Exception:  # noqa: BLE001
        return []
    if not ev or meta is None:
        return []
    date, home, away, mid = meta
    xg = {}   # xG is not used by these pizzas
    S = defaultdict(lambda: defaultdict(float))
    squads = []
    for e in ev:
        s = e.get("squadId")
        if s is not None and s not in squads:
            squads.append(s)
    if len(squads) != 2:
        return []

    for i, e in enumerate(ev):
        s = e.get("squadId")
        if s is None:
            continue
        st = S[s]
        at, action, phase = e.get("actionType"), e.get("action"), e.get("phase")
        x, y = xy(e, "start")
        ex, ey = xy(e, "end")
        attacking = e.get("currentAttackingSquadId")
        pos = (e.get("player") or {}).get("position")
        dist = (e.get("pass") or {}).get("distance")
        sp_main = (e.get("setPiece") or {}).get("mainEvent")

        if x is not None and at in ("PASS", "RECEPTION", "DRIBBLE", "GK_CATCH", "GK_SAVE", "CLEARANCE",
                                     "INTERCEPTION", "LOOSE_BALL_REGAIN", "BLOCK") and pos == "GOALKEEPER":
            st["gk_x_sum"] += x + 52.5
            st["gk_x_n"] += 1
            if at in ("CLEARANCE", "INTERCEPTION", "LOOSE_BALL_REGAIN", "BLOCK") and not (
                    x < -36 and y is not None and abs(y) <= 20.16):
                st["gk_sweep"] += 1   # defensive actions outside his own box
        if ((e.get("duel") or {}).get("duelType")) == "AERIAL_DUEL":
            st["aerials_won"] += 1
        if at == "DRIBBLE" and x is not None and ex is not None and e.get("result") == "SUCCESS":
            if ex - x >= 10 and ex >= 0:
                st["prog_carries"] += 1
            if ex >= 36 and abs(ey) <= 20.16 and not (x >= 36 and abs(y) <= 20.16):
                st["box_entries"] += 1
        if at == "PASS" and x is not None:
            st["passes"] += 1
            ok = e.get("result") == "SUCCESS" and ((e.get("pass") or {}).get("receiver") or {}).get("type") == "TEAMMATE"
            st["passes_completed"] += ok
            if ok and ex is not None:
                if (ex - x >= 10 and ex >= 0) or (ex >= 36 and abs(ey) <= 20.16 and not (x >= 36 and abs(y) <= 20.16)):
                    st["prog_passes"] += 1
                if ex >= 36 and abs(ey) <= 20.16 and not (x >= 36 and abs(y) <= 20.16):
                    st["box_entries"] += 1
                if abs(ey - y) >= 30:
                    st["switches"] += 1
            if x >= 17.5:
                st["final_third_passes"] += 1
            if x < -17.5 and phase == "IN_POSSESSION":
                st["deep_circulation"] += 1
            if x >= 0 and y is not None and abs(y) >= 20.16:
                st["wing_play"] += 1
            if action in ("LOW_CROSS", "HIGH_CROSS"):
                st["crosses"] += 1
            if ex is not None:
                dx = ex - x
                st["pass_dir_n"] += 1
                st["pass_forward"] += dx > 0
                if dist is None:
                    dist = float(np.hypot(dx, ey - y))
                if dist >= 32 and x < 0 and dx >= 15:
                    st["long_balls"] += 1
            if pos == "GOALKEEPER":
                st["gk_passes"] += 1
            if x < 10.5:
                st["passes_own60"] += 1       # passes in own 60% (denominator side of the opponent's PPDA)
        # IMPECT flips currentAttackingSquadId to the ball-winner ON the interception, so these inherently
        # defensive action types are counted as they are, not filtered on possession
        if at in DEF_TYPES and x is not None:
            st["def_x_sum"] += x + 52.5
            if pos == "CENTRAL_DEFENDER":
                st["cb_def_x_sum"] += x + 52.5
                st["cb_def_n"] += 1
            st["def_actions"] += 1
            if x < -17.5:
                st["def_low"] += 1
            elif x >= 17.5:
                st["def_high"] += 1
            if at in PPDA_TYPES and x > -10.5:
                st["ppda_actions"] += 1
        if sp_main and at in RESTARTS:
            st["restarts"] += 1
        if at == "SHOT":
            v = float(xg.get(i, 0.0))
            st["shots"] += 1
            st["xg"] += v
            st["goals"] += e.get("result") == "SUCCESS"
            if phase == "SET_PIECE" or sp_main:
                st["sp_xg"] += v
        if at == "LOOSE_BALL_REGAIN" and pos == "CENTRAL_DEFENDER" and x is not None:
            st["cb_def_x_sum"] += x + 52.5
            st["cb_def_n"] += 1
        if at == "OWN_GOAL":
            other = squads[1] if s == squads[0] else squads[0]
            S[other]["goals"] += 1

    # counters: IMPECT sequences that start in the own half in attacking transition and reach the final third
    # within 15 seconds
    seqs = defaultdict(list)
    for e in ev:
        if e.get("sequenceIndex") is not None and e.get("squadId") == e.get("currentAttackingSquadId"):
            seqs[(e["sequenceIndex"], e["squadId"])].append(e)
    for (_, s), es in seqs.items():
        npass = sum(e.get("actionType") == "PASS" for e in es)
        if npass:
            S[s]["seq_n"] += 1
            S[s]["seq_passes"] += npass
        ts = [secs(e) for e in es if secs(e) is not None]
        xs = [xy(e, "start")[0] for e in es if xy(e, "start")[0] is not None]
        if len(ts) >= 2 and ts[-1] - ts[0] >= 2 and len(xs) >= 2:
            lx, _ = xy(es[-1], "end")
            S[s]["tempo_dx"] += (lx if lx is not None else xs[-1]) - xs[0]
            S[s]["tempo_dt"] += ts[-1] - ts[0]
    for (_, s), es in seqs.items():
        first = es[0]
        fx, _ = xy(first, "start")
        if fx is None or fx >= 0 or first.get("phase") != "ATTACKING_TRANSITION" or secs(first) is None:
            continue
        t0 = secs(first)
        reached = False
        shot = False
        for e in es:
            t = secs(e)
            if t is None or t - t0 > 15:
                break
            x, _ = xy(e, "start")
            ex, _ = xy(e, "end")
            if (x is not None and x >= 17.5) or (ex is not None and ex >= 17.5):
                reached = True
            shot |= e.get("actionType") == "SHOT"
        if reached:
            S[s]["counters"] += 1
            S[s]["counter_shots"] += shot

    # counterpress: B wins the ball in open play (IMPECT flips to ATTACKING_TRANSITION); did A win it back within 5 s?
    prev_att, prev_period = None, None
    for k, e in enumerate(ev):
        att, per = e.get("currentAttackingSquadId"), e.get("periodId")
        if att is None or per is None:
            continue
        if prev_att is not None and att != prev_att and per == prev_period and e.get("phase") == "ATTACKING_TRANSITION":
            lost_by, t0 = prev_att, secs(e)
            S[lost_by]["losses"] += 1
            for e2 in ev[k + 1:]:
                t = secs(e2)
                if t is None or e2.get("periodId") != per or t - t0 > 5:
                    break
                if (e2.get("setPiece") or {}).get("mainEvent"):
                    break
                if e2.get("currentAttackingSquadId") == lost_by:
                    S[lost_by]["cp_regains"] += 1
                    break
        prev_att, prev_period = att, per

    rows = []
    for s in squads:
        o = squads[1] if s == squads[0] else squads[0]
        st, so = S[s], S[o]
        rows.append({
            "match_id": mid, "date": date, "home": home, "away": away, "squad_id": s, "opp_squad_id": o,
            "Long balls": st["long_balls"], "Deep circulation": st["deep_circulation"],
            "Wing play": st["wing_play"], "Crossing": st["crosses"],
            "Field Tilt": 100 * st["final_third_passes"] / max(st["final_third_passes"] + so["final_third_passes"], 1),
            "Low Block": 100 * st["def_low"] / max(st["def_actions"], 1),
            "High Press": 100 * st["def_high"] / max(st["def_actions"], 1),
            "Counters": st["counters"], "Set Piece": st["restarts"],
            "Verticality": st["pass_forward"] / max(st["pass_dir_n"], 1),
            "PPDA": so["passes_own60"] / max(st["ppda_actions"], 1),
            "GK Build Up": 100 * st["gk_passes"] / max(st["passes"], 1),
            "Def line height": st["cb_def_x_sum"] / st["cb_def_n"] if st["cb_def_n"] else np.nan,
            "Def action height": st["def_x_sum"] / st["def_actions"] if st["def_actions"] else np.nan,
            "GK height": st["gk_x_sum"] / st["gk_x_n"] if st["gk_x_n"] else np.nan,
            "GK sweeping": st["gk_sweep"],
            "Pass completion": 100 * st["passes_completed"] / max(st["passes"], 1),
            "Passes per possession": st["seq_passes"] / max(st["seq_n"], 1),
            "Tempo": st["tempo_dx"] / st["tempo_dt"] if st["tempo_dt"] else np.nan,
            "Progressive passes": st["prog_passes"], "Progressive carries": st["prog_carries"],
            "Switches": st["switches"], "Box entries": st["box_entries"],
            "Counterpress": 100 * st["cp_regains"] / max(st["losses"], 1),
            "Aerial share": 100 * st["aerials_won"] / max(st["aerials_won"] + so["aerials_won"], 1),
            "xG per shot": st["xg"] / st["shots"] if st["shots"] else np.nan,
            "Possession": 100 * st["passes"] / max(st["passes"] + so["passes"], 1),
            "Passes": st["passes"], "Goals": st["goals"], "Goals against": so["goals"],
            "xG": st["xg"], "xG against": so["xg"], "Set piece xG": st["sp_xg"],
            "Shots": st["shots"], "Counter shots": st["counter_shots"],
        })
    return rows


def team_names(df):
    """Squad id -> name: the id present in (nearly) every match whose filename carries that name."""
    votes = defaultdict(lambda: defaultdict(int))
    count = defaultdict(int)
    for mid, g in df.groupby("match_id"):
        ids = set(g.squad_id)
        for nm in (g.home.iat[0], g.away.iat[0]):
            count[nm] += 1
            for i in ids:
                votes[nm][i] += 1
    out = {}
    for nm, v in votes.items():
        i, c = max(v.items(), key=lambda kv: kv[1])
        if c >= 0.8 * count[nm]:
            out[i] = nm
    return out


def build(league):
    files = sorted(glob.glob(os.path.join(ROOT, league, "*.json")))
    rows = []
    with Pool(8) as pool:
        for r in pool.imap_unordered(match_rows, files, chunksize=4):
            rows += r
    df = pd.DataFrame(rows)
    tn = team_names(df)
    df["Team"] = df.squad_id.map(tn)
    df["Opponent"] = df.opp_squad_id.map(tn)
    df["Venue"] = np.where(df.Team == df.home, "Home", "Away")
    df["Match"] = df.date + "_" + df.home + " - " + df.away
    df["Result"] = np.select([df.Goals > df["Goals against"], df.Goals < df["Goals against"]], ["W", "L"], "D")
    df.insert(0, "League", league)
    order = ["League", "Match", "date", "match_id", "Team", "Opponent", "Venue", "Result", "Goals", "Goals against",
             "xG", "xG against"] + ALL_METRICS + ["Possession", "Passes", "Shots", "Set piece xG", "Counter shots",
                                              "squad_id", "opp_squad_id"]
    return df[order].sort_values(["date", "Match", "Venue"], ascending=[True, True, False]).reset_index(drop=True)


if __name__ == "__main__":
    for lg in sys.argv[1:]:
        df = build(lg)
        od = os.path.join(HERE, "data", lg)
        os.makedirs(od, exist_ok=True)
        df.to_csv(os.path.join(od, "style_per_match.csv"), index=False)
        print(lg, len(df), "team-matches,", df.Team.nunique(), "teams, unnamed:", int(df.Team.isna().sum()))
        print(df[ALL_METRICS].describe().loc[["mean", "min", "max"]].round(2).T.to_string())