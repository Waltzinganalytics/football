"""xPrevention 1.2 step 1 (as 1.0, plus delivery qualifiers): parse Eredivisie Opta (Scoresway) JSONs into one slim event table.

Output: data/events.parquet, one row per on-ball event, every season 2016/17 to 2026/27.
Coordinates stay in Opta 0-100 units from the acting team's perspective (attacking to x=100).
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

ROOT = Path(os.environ.get("OPTA_ROOT", "opta"))              # <season>/Eredivisie/*.json
OUT = Path(__file__).resolve().parent / "data" / "events.parquet"

# qualifier flags kept as 0/1 columns
FLAG_Q = {
    1: "q_long", 2: "q_cross", 3: "q_headpass", 4: "q_through", 5: "q_fk_taken", 6: "q_corner_taken",
    9: "q_penalty", 15: "q_head", 22: "q_regular", 23: "q_fastbreak", 24: "q_setpiece", 25: "q_from_corner",
    26: "q_direct_fk", 28: "q_own_goal", 29: "q_assisted", 72: "q_left", 82: "q_blocked", 89: "q_1v1",
    107: "q_throwin", 155: "q_chipped", 195: "q_pullback", 156: "q_layoff", 157: "q_launch", 168: "q_flickon", 223: "q_inswing", 224: "q_outswing",
    214: "q_bigchance", 328: "q_firsttouch",
}
VAL_Q = {140: "end_x", 141: "end_y", 212: "length"}
SKIP_TYPES = {17, 18, 19, 20, 21, 24, 25, 27, 28, 30, 32, 34, 35, 36, 37, 38, 39, 40, 43, 47, 55, 57, 58, 63, 64, 65, 66, 67, 68, 69, 70, 71, 75, 76, 77, 79, 80, 81, 82, 83, 84}


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def abs_sec(e) -> float:
    p = int(e.get("periodId", 1))
    m, s = float(e.get("timeMin", 0)), float(e.get("timeSec", 0))
    # period offsets keep time monotonic and leave a gap between halves
    return {1: 0, 2: 3000, 3: 6000, 4: 7000}.get(p, 8000) + (m - {1: 0, 2: 45, 3: 90, 4: 105}.get(p, 0)) * 60 + s


def parse_file(path: Path) -> pd.DataFrame | None:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    ev = raw.get("event", [])
    if not ev:
        return None
    season = path.parent.parent.name
    gk_ids: set[str] = set()
    teams: list[str] = []
    for e in ev:
        if e.get("typeId") == 34:
            tid = str(e.get("contestantId"))
            if tid not in teams:
                teams.append(tid)
            qm = {q["qualifierId"]: q.get("value") for q in e.get("qualifier", [])}
            pids = [x.strip() for x in str(qm.get(30, "")).split(",")]
            pos = [x.strip() for x in str(qm.get(44, "")).split(",")]
            for p_, ps in zip(pids, pos):
                if ps == "1":
                    gk_ids.add(p_)
    if len(teams) != 2:
        teams = sorted({str(e.get("contestantId")) for e in ev if e.get("contestantId")})[:2]
    if len(teams) != 2:
        return None
    rows = []
    for i, e in enumerate(ev):
        t = e.get("typeId")
        if t in SKIP_TYPES or e.get("periodId") not in (1, 2, 3, 4):
            continue
        tid = str(e.get("contestantId"))
        if tid not in teams:
            continue
        qm = {q["qualifierId"]: q.get("value", True) for q in e.get("qualifier", [])}
        pid = e.get("playerId")
        r = {
            "season": season, "match_id": path.stem, "idx": i, "event_id": e.get("eventId"),
            "period": int(e.get("periodId")), "t": abs_sec(e), "team_id": tid,
            "opp_id": teams[1] if tid == teams[0] else teams[0],
            "player_id": pid, "player_name": e.get("playerName"), "is_gk": int(pid in gk_ids),
            "type_id": int(t), "outcome": int(e.get("outcome", 0) or 0),
            "x": _f(e.get("x")), "y": _f(e.get("y")),
            "goal_y": _f(qm.get(102)), "goal_z": _f(qm.get(103)),
            "related_eid": _f(qm.get(55)),
        }
        for q, name in FLAG_Q.items():
            r[name] = int(q in qm)
        for q, name in VAL_Q.items():
            r[name] = _f(qm.get(q))
        rows.append(r)
    return pd.DataFrame(rows)


def main() -> None:
    files = sorted(ROOT.glob("*/Eredivisie/*.json"))
    print(f"{len(files)} match files", flush=True)
    with Pool(8) as pool:
        dfs = [d for d in pool.imap_unordered(parse_file, files, chunksize=8) if d is not None]
    df = pd.concat(dfs, ignore_index=True).sort_values(["match_id", "idx"]).reset_index(drop=True)
    for c in df.columns:
        if c.startswith("q_"):
            df[c] = df[c].astype("int8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(df.shape, df.match_id.nunique(), "matches", flush=True)
    print(df.groupby("season").match_id.nunique())
    gk = df[df.is_gk == 1]
    print(gk.groupby(["type_id", "outcome"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    sys.exit(main())
