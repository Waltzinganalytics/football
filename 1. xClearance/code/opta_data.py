"""Opta Box Clearance Relief Model (xClearance), data step.

Parses Opta F24/MA3-style match JSONs into:
  out/opta/clearances.parquet   all box/D clearances after a delivery into the box
  out/opta/deliveries.parquet   every delivery into the box + first contact + shot_10s
  out/opta/sequences.parquet    events within 25 s after each clearance (for Markov chain)
  out/opta/minutes.parquet      player minutes from lineups (typeId=34) & subs (18/19)

Default competitions (2024-2027):
  Eredivisie, Eerste Divisie, Belgium First Division A, Belgium Challenger Pro

Run:
  python opta_data.py                     # default 4 comps (2024-2027)
  python opta_data.py "Eredivisie 2026-2027"
  python opta_data.py --all               # all comps/seasons in OPTA_ROOT
"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

OPTA_ROOT = Path(os.environ.get("OPTA_ROOT", "data/opta"))  # folder of Opta match JSONs: <competition>/<season>/*.json
OUT = Path(__file__).parent / "out" / "opta"

DEFAULT_SEASONS = [
    ("Eredivisie", "Eredivisie 2024-2025"),
    ("Eredivisie", "Eredivisie 2025-2026"),
    ("Eredivisie", "Eredivisie 2026-2027"),
    ("Eerste Divisie", "Eerste Divisie 2024-2025"),
    ("Eerste Divisie", "Eerste Divisie 2025-2026"),
    ("Eerste Divisie", "Eerste Divisie 2026-2027"),
    ("Belgium First Division A", "Belgium First Division A 2024-2025"),
    ("Belgium First Division A", "Belgium First Division A 2025-2026"),
    ("Belgium First Division A", "Belgium First Division A 2026-2027"),
    ("Belgium Challenger Pro", "Belgium Challenger Pro League 2024-2025"),
    ("Belgium Challenger Pro", "Belgium Challenger Pro League 2025-2026"),
    ("Belgium Challenger Pro", "Belgium Challenger Pro League 2026-2027"),
]

# Pitch geometry in 105x68m centered coordinates (own goal at x = -52.5, left = +y)
# Opta 18-yard box is x <= 17.0 (xm <= -34.65), y in [21.1, 78.9] (|ym| <= 19.652)
BOX_X, BOX_Y = -34.65, 20.16
SIX_X, SIX_Y = -46.41, 9.16
SPOT_X, D_R = -41.5, 9.15
NEAR_FAR_X = -43.5
CLEAR_MIN_DIST = 18.0
MAX_DELAY = 8.0
WINDOWS = (5, 10)
SEQ_WINDOW = 25.0
SECOND_BALL_WINDOW = 12.0
OWN_THIRD = -17.5

# Opta typeIds
T_PASS = 1
T_TAKE_ON = 3
T_FOUL = 4
T_OUT = 5
T_CORNER_AWARDED = 6
T_TACKLE = 7
T_INTERCEPTION = 8
T_SAVE = 10
T_CLAIM = 11
T_CLEARANCE = 12
T_SHOTS = {13, 14, 15, 16}
T_GOAL = 16
T_SUB_OFF = 18
T_SUB_ON = 19
T_TEAM_SETUP = 34
T_PUNCH = 41
T_AERIAL = 44
T_RECOVERY = 49
T_DISPOSSESSED = 50
T_GK_PICKUP = 52
T_CROSS_NOT_CLAIMED = 53
T_SMOTHER = 54
T_BALL_TOUCH = 61
T_CARD = 17

GK_ACTIONS = {T_SAVE, T_CLAIM, T_PUNCH, T_GK_PICKUP, T_CROSS_NOT_CLAIMED, T_SMOTHER}
CONTROL_EVENTS = {T_PASS, T_TAKE_ON, T_INTERCEPTION, T_CLAIM, T_CLEARANCE, T_RECOVERY, T_GK_PICKUP, T_BALL_TOUCH} | T_SHOTS
POS_MAP = {"1": "GK", "2": "DF", "3": "MF", "4": "FW", "5": "SUB"}


def to_xm(x):
    return (x - 50.0) * 1.05


def to_ym(y):
    return (y - 50.0) * 0.68


def in_box(xm, ym):
    return (xm <= BOX_X) & (np.abs(ym) <= BOX_Y)


def zone(xm, ym):
    if xm > BOX_X or abs(ym) > BOX_Y:
        return 8 if (xm > BOX_X and np.hypot(xm - SPOT_X, ym) <= D_R) else 0
    if abs(ym) <= SIX_Y:
        return 1 if xm <= SIX_X else (2 if xm <= SPOT_X else 3)
    near = xm <= NEAR_FAR_X
    if ym > 0:
        return 4 if near else 5
    return 6 if near else 7


def lane(ym):
    if ym > BOX_Y:
        return "Wide L"
    if ym > SIX_Y:
        return "HS L"
    if ym >= -SIX_Y:
        return "Central"
    if ym >= -BOX_Y:
        return "HS R"
    return "Wide R"


def parse_ts(s):
    if not s:
        return np.nan
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return np.nan


def parse_teams_from_filename(fname):
    stem = fname.stem
    if "_" in stem:
        date_str, match_str = stem.split("_", 1)
    else:
        date_str, match_str = "", stem
    if " - " in match_str:
        home, away = match_str.split(" - ", 1)
    else:
        home, away = "Home", "Away"
    return date_str, home.strip(), away.strip()


def qmap(ev):
    return {q["qualifierId"]: q.get("value") for q in ev.get("qualifier", ())}


def parse_match(path, competition, season):
    with open(path) as f:
        data = json.load(f)
    md = data.get("matchDetails", {})
    evs = data.get("event", [])
    if not evs:
        return [], [], [], []

    date_str, home_name, away_name = parse_teams_from_filename(path)
    match_id = f"{season}::{path.stem}"
    match_len = float(md.get("matchLengthMin") or 90)

    # Extract lineups, positions, and minutes from typeId=34 & subs (18/19)
    lineups = [e for e in evs if e.get("typeId") == T_TEAM_SETUP]
    team_names = {}
    player_pos = {}
    starters = {}  # (squad_id, pid) -> (start_min, pos)
    if len(lineups) >= 2:
        team_names[lineups[0]["contestantId"]] = home_name
        team_names[lineups[1]["contestantId"]] = away_name
    for lu in lineups:
        sq = lu["contestantId"]
        qs = qmap(lu)
        pids = [p.strip() for p in str(qs.get(30, "")).split(",") if p.strip()]
        poss = [p.strip() for p in str(qs.get(44, "")).split(",") if p.strip()]
        for idx_p, pid in enumerate(pids):
            pos_code = poss[idx_p] if idx_p < len(poss) else "5"
            pos = POS_MAP.get(pos_code, "SUB")
            player_pos[(sq, pid)] = pos
            if pos_code != "5":
                starters[(sq, pid)] = [0.0, match_len, pos]

    sub_on, sub_off = {}, {}
    for e in evs:
        tid = e.get("typeId")
        pid = e.get("playerId")
        sq = e.get("contestantId")
        if not pid or not sq:
            continue
        m = float(e.get("timeMin", 0)) + float(e.get("timeSec", 0)) / 60.0
        if tid == T_SUB_OFF:
            sub_off[(sq, pid)] = m
        elif tid == T_SUB_ON:
            sub_on[(sq, pid)] = m

    min_rows = []
    seen_players = set(starters.keys()) | set(sub_on.keys())
    for sq, pid in seen_players:
        if (sq, pid) in starters:
            s_m, e_m, pos = starters[(sq, pid)]
            e_m = sub_off.get((sq, pid), e_m)
        else:
            s_m = sub_on.get((sq, pid), match_len)
            e_m = sub_off.get((sq, pid), match_len)
            pos = player_pos.get((sq, pid), "SUB")
        mins = max(0.0, e_m - s_m)
        if mins > 0:
            min_rows.append(dict(
                competition=competition, season=season, match_id=match_id,
                squad_id=sq, team=team_names.get(sq, sq), player_id=pid,
                position=pos, minutes=mins,
            ))

    # Build period-level event stream (periods 1 and 2, plus extra time 3,4 if any)
    play_evs = [e for e in evs if e.get("periodId") in (1, 2, 3, 4) and e.get("typeId") not in (T_TEAM_SETUP, 43, 30, 32, 27, 28, 40)]
    if not play_evs:
        return [], [], [], min_rows

    # Compute running score_diff in home/away perspective
    home_id = lineups[0]["contestantId"] if lineups else None
    away_id = lineups[1]["contestantId"] if len(lineups) > 1 else None
    opp_map = {home_id: away_id, away_id: home_id} if (home_id and away_id) else {}

    # Group by periodId
    by_period = {}
    for e in play_evs:
        by_period.setdefault(e["periodId"], []).append(e)

    clr_rows, del_rows, seq_rows = [], [], []
    home_goals, away_goals = 0, 0
    reds = {home_id: 0, away_id: 0}

    for per in sorted(by_period.keys()):
        pevs = by_period[per]
        n = len(pevs)
        t_arr = np.empty(n, dtype=float)
        tid_arr = np.empty(n, dtype=int)
        sq_arr = np.empty(n, dtype=object)
        pid_arr = np.empty(n, dtype=object)
        pname_arr = np.empty(n, dtype=object)
        out_arr = np.empty(n, dtype=int)
        x_arr = np.empty(n, dtype=float)
        y_arr = np.empty(n, dtype=float)
        ex_arr = np.full(n, np.nan)
        ey_arr = np.full(n, np.nan)
        qs_list = [None] * n
        hg_arr = np.empty(n, dtype=int)
        ag_arr = np.empty(n, dtype=int)
        hr_arr = np.empty(n, dtype=int)
        ar_arr = np.empty(n, dtype=int)

        t0 = None
        for i, e in enumerate(pevs):
            ts = parse_ts(e.get("timeStamp"))
            if t0 is None and not np.isnan(ts):
                t0 = ts
            if not np.isnan(ts) and t0 is not None:
                t_arr[i] = ts - t0
            else:
                t_arr[i] = float(e.get("timeMin", 0)) * 60.0 + float(e.get("timeSec", 0))
            tid_arr[i] = int(e.get("typeId", 0))
            sq_arr[i] = e.get("contestantId", "")
            pid_arr[i] = e.get("playerId", "")
            pname_arr[i] = e.get("playerName", "")
            out_arr[i] = int(e.get("outcome", 0))
            x_arr[i] = to_xm(float(e.get("x", 50.0)))
            y_arr[i] = to_ym(float(e.get("y", 50.0)))
            qs = qmap(e)
            qs_list[i] = qs
            if 140 in qs and qs[140] is not None:
                ex_arr[i] = to_xm(float(qs[140]))
            if 141 in qs and qs[141] is not None:
                ey_arr[i] = to_ym(float(qs[141]))
            hg_arr[i] = home_goals
            ag_arr[i] = away_goals
            hr_arr[i] = reds[home_id]
            ar_arr[i] = reds[away_id]
            if tid_arr[i] == T_CARD and (32 in qs or 33 in qs) and sq_arr[i] in reds:
                reds[sq_arr[i]] += 1
            if tid_arr[i] == T_GOAL:
                is_og = 28 in qs
                scorer_sq = sq_arr[i]
                if (scorer_sq == home_id and not is_og) or (scorer_sq == away_id and is_og):
                    home_goals += 1
                elif (scorer_sq == away_id and not is_og) or (scorer_sq == home_id and is_og):
                    away_goals += 1

        last_restart = {}  # squad_id -> (dtype, t)
        used_clear = set()

        for i in range(n):
            if tid_arr[i] != T_PASS:
                continue
            qs = qs_list[i]
            A = sq_arr[i]
            is_corner = 6 in qs
            is_fk = 5 in qs
            is_throw = 107 in qs
            is_gk = 124 in qs
            if is_corner:
                last_restart[A] = ("Corner", t_arr[i])
            elif is_fk:
                last_restart[A] = ("Free kick", t_arr[i])

            if is_throw or is_gk:
                continue
            if np.isnan(ex_arr[i]) or np.isnan(ey_arr[i]):
                continue

            # Delivery into the defending box (attacking frame: box at x >= -BOX_X = +34.65)
            into_box = (ex_arr[i] >= -BOX_X) and (abs(ey_arr[i]) <= BOX_Y)
            if not into_box:
                continue

            is_cross = 2 in qs
            is_aerial_wide = (155 in qs or 1 in qs) and abs(y_arr[i]) > BOX_Y
            if is_corner:
                dtype = "Corner"
                d_action = "Corner"
            elif is_fk:
                dtype = "Free kick"
                d_action = "Free kick"
            elif is_cross or is_aerial_wide:
                lr = last_restart.get(A)
                if lr and (t_arr[i] - lr[1]) <= 20.0:
                    dtype = lr[0]
                else:
                    dtype = "Open play"
                d_action = "Cross" if is_cross else ("Chipped" if 155 in qs else "Long")
            else:
                continue

            D = opp_map.get(A)
            if not D:
                continue

            # Find first contact & first defending clearance within MAX_DELAY
            fc_who, fc_pid, fc_pname, fc_sq = "None", None, None, None
            shot_10s = 0
            clear_idx = None
            gk_touch, gk_zone_val = 0, 0
            opp_touches_between = 0

            for k in range(i + 1, n):
                dt = t_arr[k] - t_arr[i]
                if dt > 10.0:
                    break
                tk = tid_arr[k]
                sqk = sq_arr[k]
                if tk in T_SHOTS and sqk == A:
                    shot_10s = 1
                if fc_who == "None" and tk in (CONTROL_EVENTS | GK_ACTIONS | {T_TACKLE}):
                    if sqk == D:
                        fc_who = "GK" if (tk in GK_ACTIONS or player_pos.get((D, pid_arr[k])) == "GK") else "Defender"
                    else:
                        fc_who = "Attacker"
                    fc_pid, fc_pname, fc_sq = pid_arr[k], pname_arr[k], sqk

                if dt <= MAX_DELAY and clear_idx is None:
                    if sqk == D and tk in GK_ACTIONS:
                        gk_touch = 1
                        gk_zone_val = zone(x_arr[k], y_arr[k])
                    if sqk == A and tk in ({T_PASS, T_TAKE_ON, T_BALL_TOUCH, T_RECOVERY} | T_SHOTS):
                        opp_touches_between += 1
                    if sqk == D and tk == T_CLEARANCE and k not in used_clear:
                        z_c = zone(x_arr[k], y_arr[k])
                        if z_c > 0:
                            clear_idx = k

            del_from_byline = int(x_arr[i] >= 46.0)
            del_cutback = int(195 in qs or 156 in qs)
            del_cross_face = int((y_arr[i] * ey_arr[i]) < 0)
            del_chipped = int(155 in qs)
            del_long = int(1 in qs)

            del_rows.append(dict(
                competition=competition, season=season, match_id=match_id, date=date_str,
                period=per, t=t_arr[i], att_squad_id=A, def_squad_id=D,
                delivery=dtype, delivery_action=d_action,
                delivery_x=x_arr[i], delivery_y=y_arr[i],
                delivery_end_x=ex_arr[i], delivery_end_y=ey_arr[i],
                del_from_byline=del_from_byline, del_cutback=del_cutback,
                del_cross_face=del_cross_face, del_chipped=del_chipped, del_long=del_long,
                first_contact=fc_who, fc_player_id=fc_pid, fc_player_name=fc_pname,
                fc_squad_id=fc_sq, shot_10s=shot_10s,
            ))

            if clear_idx is None:
                continue

            used_clear.add(clear_idx)
            c = clear_idx
            c_qs = qs_list[c]
            cx, cy = x_arr[c], y_arr[c]
            z_c = zone(cx, cy)
            dist_goal = float(np.hypot(cx - (-52.5), cy))
            lx, ly = ex_arr[c], ey_arr[c]
            out_of_play = int(167 in c_qs)
            if np.isnan(lx) or np.isnan(ly):
                length = float(c_qs[212]) if 212 in c_qs and c_qs[212] is not None else np.nan
                land_dist = np.nan
                ang = np.nan
                ln = "Unknown"
                qualifies = False
            else:
                length = float(np.hypot(lx - cx, ly - cy))
                land_dist = float(np.hypot(lx - (-52.5), ly))
                ang = float(np.degrees(np.arctan2(ly - cy, lx - cx)))
                ln = lane(ly)
                qualifies = bool((not in_box(lx, ly)) and (land_dist >= CLEAR_MIN_DIST))

            headed = int(15 in c_qs)
            if headed:
                body = "Head"
            elif 72 in c_qs:
                body = "LeftFoot"
            elif 20 in c_qs:
                body = "RightFoot"
            else:
                body = "Other"

            # Pressure & siege proxies strictly before/at the clearance
            contested = 0
            opp_box_5s = 0
            siege_15s = 0
            opp_shots_60s = 0
            for k in range(max(0, c - 60), min(n, c + 10)):
                dt_c = t_arr[k] - t_arr[c]
                if abs(dt_c) <= 1.2 and tid_arr[k] in (T_AERIAL, T_TACKLE, T_FOUL) and sq_arr[k] == A:
                    contested = 1
                if sq_arr[k] == A and dt_c < 0.0:
                    if -5.0 <= dt_c and x_arr[k] >= -BOX_X and abs(y_arr[k]) <= BOX_Y:
                        opp_box_5s += 1
                    if -15.0 <= dt_c and x_arr[k] >= -OWN_THIRD:
                        siege_15s += 1
                    if -60.0 <= dt_c and tid_arr[k] in T_SHOTS:
                        opp_shots_60s += 1

            # v3 pre-clearance context (strictly before the clearance)
            # Attacking possession: walk back from the delivery to the last defending control action
            j = i - 1
            while j >= 0 and not (sq_arr[j] == D and tid_arr[j] in CONTROL_EVENTS) and (t_arr[i] - t_arr[j]) <= 120.0:
                j -= 1
            ps = j + 1
            while ps < i and sq_arr[ps] != A:
                ps += 1
            poss_dur = float(t_arr[i] - t_arr[ps])
            poss_passes = int(sum(1 for k in range(ps, i) if sq_arr[k] == A and tid_arr[k] == T_PASS))
            poss_start_x = float(x_arr[ps])  # attacking frame
            att_ft_30, att_df_fwd_60, def_box_10 = set(), set(), set()
            k = c - 1
            while k >= 0 and (t_arr[c] - t_arr[k]) <= 60.0:
                dtb = t_arr[c] - t_arr[k]
                if sq_arr[k] == A and pid_arr[k]:
                    if x_arr[k] >= -OWN_THIRD and dtb <= 30.0:
                        att_ft_30.add(pid_arr[k])
                    if x_arr[k] >= 0.0 and player_pos.get((A, pid_arr[k])) == "DF":
                        att_df_fwd_60.add(pid_arr[k])
                elif sq_arr[k] == D and pid_arr[k] and dtb <= 10.0 and in_box(x_arr[k], y_arr[k]):
                    def_box_10.add(pid_arr[k])
                k -= 1
            shot_between = int(any(tid_arr[k] in T_SHOTS and sq_arr[k] == A for k in range(i + 1, c)))
            def_touches_between = int(sum(1 for k in range(i + 1, c) if sq_arr[k] == D))
            def_aerial_won = int(any(tid_arr[k] == T_AERIAL and sq_arr[k] == D and out_arr[k] == 1
                                     and (t_arr[c] - t_arr[k]) <= 2.0 for k in range(max(i + 1, c - 6), c + 1)))
            reds_d = hr_arr[c] if D == home_id else ar_arr[c]
            reds_a = ar_arr[c] if D == home_id else hr_arr[c]

            c_pid = pid_arr[c]
            c_pos = player_pos.get((D, c_pid), "SUB")
            gk_clear = int(c_pos == "GK")
            score_diff = (hg_arr[c] - ag_arr[c]) if D == home_id else (ag_arr[c] - hg_arr[c])

            # Outcomes at 5s and 10s, plus shot_25s, second ball, and Markov sequence
            fail_5, fail_10 = "none", "none"
            shot_10, shot_25 = 0, 0
            sb_won, sb_x, sb_y, sb_dt, sb_team = np.nan, np.nan, np.nan, np.nan, None
            sb_found = False

            for k in range(c + 1, n):
                dt = t_arr[k] - t_arr[c]
                if dt > SEQ_WINDOW:
                    break
                tk = tid_arr[k]
                sqk = sq_arr[k]
                qk = qs_list[k]
                by_def = (sqk == D)
                # Convert event coords to defending team D's frame (D's goal at -52.5)
                xd = x_arr[k] if by_def else -x_arr[k]
                yd = y_arr[k] if by_def else -y_arr[k]

                # Second ball (first controlled action within 12s)
                if not sb_found and dt <= SECOND_BALL_WINDOW and tk in CONTROL_EVENTS:
                    sb_found = True
                    sb_won = 1.0 if by_def else 0.0
                    sb_x, sb_y, sb_dt = xd, yd, dt
                    sb_team = "D" if by_def else "O"

                # Shot tracking
                is_opp_shot = (tk in T_SHOTS and not by_def) or (tk == T_GOAL and 28 in qk and by_def)
                if is_opp_shot:
                    shot_25 = 1
                    if dt <= 10.0:
                        shot_10 = 1

                # Failure checks for 5s and 10s windows
                if dt <= 10.0:
                    f_reason = None
                    if is_opp_shot:
                        f_reason = "shot"
                    elif not by_def and ((tk == T_PASS and 6 in qk) or (tk == T_CORNER_AWARDED and out_arr[k] == 1)):
                        f_reason = "corner"
                    elif not by_def and tk == T_PASS and 107 in qk and xd <= OWN_THIRD:
                        f_reason = "throw_in"
                    elif not by_def and tk == T_PASS and 5 in qk and xd <= OWN_THIRD:
                        f_reason = "free_kick"
                    elif not by_def and (
                        (tk in (T_PASS, T_TAKE_ON, T_RECOVERY, T_BALL_TOUCH) and in_box(xd, yd))
                        or (tk == T_PASS and out_arr[k] == 1 and not np.isnan(ex_arr[k]) and in_box(-ex_arr[k], -ey_arr[k]))
                    ):
                        f_reason = "box_entry"

                    if f_reason:
                        if fail_10 == "none":
                            fail_10 = f_reason
                        if dt <= 5.0 and fail_5 == "none":
                            fail_5 = f_reason

                # Sequence row for Markov chain (up to 25 s)
                if tk in (CONTROL_EVENTS | T_SHOTS | {T_PASS, T_CORNER_AWARDED}):
                    if tk == T_CORNER_AWARDED and out_arr[k] == 1:
                        action_lbl = "CORNER"
                        seq_rows.append(dict(
                            competition=competition, season=season, match_id=match_id,
                            clear_idx=c, dt=dt, opp_squad_id=A, def_squad_id=D,
                            by_def=by_def, action_lbl=action_lbl, x=xd, y=yd,
                        ))
                    elif tk != T_CORNER_AWARDED:
                        action_lbl = "SHOT" if tk in T_SHOTS else (
                            "CORNER" if (tk == T_PASS and 6 in qk) else (
                            "THROW_IN" if (tk == T_PASS and 107 in qk) else (
                            "FREE_KICK" if (tk == T_PASS and 5 in qk) else (
                            "GOAL_KICK" if (tk == T_PASS and 124 in qk) else "OTHER"))))
                        sx, sy = xd, yd
                        if not by_def and tk == T_PASS and out_arr[k] == 1 and not np.isnan(ex_arr[k]) and in_box(-ex_arr[k], -ey_arr[k]):
                            sx, sy = -ex_arr[k], -ey_arr[k]
                        seq_rows.append(dict(
                            competition=competition, season=season, match_id=match_id,
                            clear_idx=c, dt=dt, opp_squad_id=A, def_squad_id=D,
                            by_def=by_def, action_lbl=action_lbl, x=sx, y=sy,
                        ))

            clr_rows.append(dict(
                competition=competition, season=season, match_id=match_id, date=date_str,
                period=per, t=t_arr[c], minute=int(pevs[c].get("timeMin", 0)),
                clear_idx=c, squad_id=D, team=team_names.get(D, D),
                opp_squad_id=A, opp_team=team_names.get(A, A),
                player_id=c_pid, player_name=pname_arr[c], position=c_pos,
                zone=z_c, x=cx, y=cy, dist_goal=dist_goal,
                delivery=dtype, delivery_action=d_action,
                delivery_x=x_arr[i], delivery_y=y_arr[i],
                delivery_end_x=ex_arr[i], delivery_end_y=ey_arr[i],
                del_from_byline=del_from_byline, del_cutback=del_cutback,
                del_cross_face=del_cross_face, del_chipped=del_chipped, del_long=del_long,
                delivery_dt=t_arr[c] - t_arr[i],
                first_contact=int(opp_touches_between == 0),
                headed=headed, body=body, contested=contested, opp_box_5s=opp_box_5s,
                siege_15s=siege_15s, opp_shots_60s=opp_shots_60s,
                gk_clear=gk_clear, gk_touch=gk_touch, gk_zone=gk_zone_val,
                score_diff=score_diff,
                poss_dur=poss_dur, poss_passes=poss_passes, poss_start_x=poss_start_x,
                att_ft_players_30s=len(att_ft_30), att_df_fwd_60s=len(att_df_fwd_60),
                def_box_players_10s=len(def_box_10), shot_between=shot_between,
                opp_touches_between=opp_touches_between, def_touches_between=def_touches_between,
                def_aerial_won=def_aerial_won, man_diff=int(reds_a - reds_d),
                land_x=lx, land_y=ly, land_dist=land_dist, length=length, angle=ang,
                abs_angle=abs(ang) if not np.isnan(ang) else np.nan,
                gain_x=(lx - cx) if not np.isnan(lx) else np.nan,
                land_in_own_third=int(lx <= OWN_THIRD) if not np.isnan(lx) else 0,
                land_dist_sideline=(34.0 - abs(ly)) if not np.isnan(ly) else np.nan,
                lane=ln, out_of_play=out_of_play, qualifies=qualifies,
                relief_5s=int(fail_5 == "none"), relief_10s=int(fail_10 == "none"),
                fail_5s=fail_5, fail_10s=fail_10, shot_10s=shot_10, shot_25s=shot_25,
                second_ball_won=sb_won, second_ball_x=sb_x, second_ball_y=sb_y,
                second_ball_dt=sb_dt, second_ball_team=sb_team,
            ))

    return clr_rows, del_rows, seq_rows, min_rows


def discover_seasons(args):
    if "--all" in args:
        pairs = []
        for comp_dir in sorted(OPTA_ROOT.iterdir()):
            if not comp_dir.is_dir() or comp_dir.name.startswith(".") or comp_dir.name == "_CB_Signature":
                continue
            subs = sorted([d for d in comp_dir.iterdir() if d.is_dir() and not d.name.startswith(".")])
            if subs:
                for s in subs:
                    pairs.append((comp_dir.name, s.name, s))
            else:
                pairs.append((comp_dir.name, comp_dir.name, comp_dir))
        return pairs
    if args:
        pairs = []
        for a in args:
            # Match either season folder name or competition folder name
            found = False
            for comp_dir in sorted(OPTA_ROOT.iterdir()):
                if not comp_dir.is_dir() or comp_dir.name.startswith("."):
                    continue
                if comp_dir.name == a:
                    subs = sorted([d for d in comp_dir.iterdir() if d.is_dir() and not d.name.startswith(".")])
                    if subs:
                        for s in subs:
                            pairs.append((comp_dir.name, s.name, s))
                    else:
                        pairs.append((comp_dir.name, comp_dir.name, comp_dir))
                    found = True
                elif (comp_dir / a).is_dir():
                    pairs.append((comp_dir.name, a, comp_dir / a))
                    found = True
            if not found:
                print(f"Warning: '{a}' not found under {OPTA_ROOT}")
        return pairs
    return [(c, s, OPTA_ROOT / c / s) for c, s in DEFAULT_SEASONS if (OPTA_ROOT / c / s).is_dir()]


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    seasons = discover_seasons(sys.argv[1:])
    print(f"Parsing {len(seasons)} season folder(s)...")

    all_clr, all_del, all_seq, all_min = [], [], [], []
    for comp, season, sdir in seasons:
        files = sorted([f for f in sdir.glob("*.json") if not f.name.startswith("._")])
        n_c = 0
        for f in files:
            c, d, s, m = parse_match(f, comp, season)
            all_clr.extend(c)
            all_del.extend(d)
            all_seq.extend(s)
            all_min.extend(m)
            n_c += len(c)
        print(f"  {season:38s}: {len(files):3d} matches -> {n_c:5d} box clearances")

    clr = pd.DataFrame(all_clr)
    dl = pd.DataFrame(all_del)
    seq = pd.DataFrame(all_seq)
    mins = pd.DataFrame(all_min).groupby(["competition", "squad_id", "team", "player_id"], as_index=False).agg(
        minutes=("minutes", "sum"), position=("position", lambda s: s.mode().iat[0])
    )

    clr.to_parquet(OUT / "clearances.parquet", index=False)
    dl.to_parquet(OUT / "deliveries.parquet", index=False)
    seq.to_parquet(OUT / "sequences.parquet", index=False)
    mins.to_parquet(OUT / "minutes.parquet", index=False)

    print(f"\nDone in {time.time() - t0:.1f}s")
    print(f"Deliveries: {len(dl):,} | Clearances: {len(clr):,} (qualifies: {clr['qualifies'].sum():,})")
    print(f"Relief 10s (all): {clr['relief_10s'].mean():.3f} | (qualifies): {clr.loc[clr['qualifies'], 'relief_10s'].mean():.3f}")
    print(f"Fail 10s breakdown:\n{clr.loc[clr['qualifies'], 'fail_10s'].value_counts(normalize=True).round(3)}")


if __name__ == "__main__":
    main()
