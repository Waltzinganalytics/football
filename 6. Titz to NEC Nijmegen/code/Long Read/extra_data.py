"""Sections 5 to 15: defensive action zones, where conceded transition chances start, and NEC players. Own direction of play = left to right."""
import sys, json
from pathlib import Path
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); from extract import SRC, PLAYOFF
DEF = {"INTERCEPTION", "LOOSE_BALL_REGAIN", "GROUND_DUEL", "BLOCK", "FOUL", "CLEARANCE"}; H = Path(__file__).resolve().parent
C = lambda e, k: ((e.get(k) or {}).get("adjCoordinates") or {})
def one(a):
    (lg, se), f = a; mid = int(f.stem.split("_")[-1])
    if mid in PLAYOFF: return [], [], [], []
    ev = json.load(open(f)); ids = [s for s, _ in Counter(e["squadId"] for e in ev if e.get("squadId")).most_common(2)]; Z = {s: Counter() for s in ids}; T = []; P = defaultdict(Counter); first = {}
    for e in ev:
        s = e.get("squadId"); at = e["actionType"]; c = C(e, "start"); x, y = c.get("x"), c.get("y")
        if s not in Z: continue
        k = (e.get("sequenceIndex"), e.get("currentAttackingSquadId"))
        if e.get("phase") == "ATTACKING_TRANSITION" and s == k[1] and k not in first and x is not None: first[k] = (x, y)
        if x is None: continue
        if at in DEF: Z[s][min(max(int((x + 52.5) / 17.5), 0), 5), min(max(int((y + 34) / 13.6), 0), 4)] += 1
        if at == "SHOT" and e.get("phase") == "ATTACKING_TRANSITION" and k in first and "PENALTY" not in str(e.get("action")):
            o = ids[1 - ids.index(s)]; T.append(dict(league=lg, season=se, match=mid, squadId=o, x=-first[k][0], y=-first[k][1], goal=e.get("result") == "SUCCESS"))  # flipped: seen by the team that lost the ball
        p = e.get("player") or {}
        if at == "PASS" and p.get("position") == "GOALKEEPER": Z[s]["gk", "n"] += 1; Z[s]["gk", "ok"] += e.get("result") == "SUCCESS"
        if lg == "Eredivisie" and s == 814 and p.get("id"):
            q = P[p["id"], p.get("name")]; q["ev"] += 1; q["pos_" + str(p.get("position"))] += 1
            if at == "PASS":
                ok = e.get("result") == "SUCCESS"; e2 = C(e, "end"); q["pass"] += 1; q["ok"] += ok
                if x < -17.5 and e.get("phase") == "IN_POSSESSION": q["own3"] += 1; q["own3ok"] += ok
                if ok and e2.get("y") is not None and abs(e2["y"] - y) >= 30: q["switch"] += 1
                if (e.get("pressure") or 0) >= 60: q["press"] += 1; q["pressok"] += ok
                if e.get("action") in ("LOW_CROSS", "HIGH_CROSS"): q["cross"] += 1
    return [dict(league=lg, season=se, match=mid, squadId=s, zx=a, zy=b, n=n) for s, c in Z.items() for (a, b), n in c.items() if a != "gk"], T, [dict(season=se, match=mid, id=i, name=n, **c) for (i, n), c in P.items()], [dict(league=lg, season=se, match=mid, squadId=s, n=c["gk", "n"], ok=c["gk", "ok"]) for s, c in Z.items()]
if __name__ == "__main__":
    jobs = [(k, f) for k, p in SRC.items() for f in sorted(p.glob("*.json"))]
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(one, jobs, chunksize=20))
    for i, n in enumerate(("def_zones", "transitions", "players", "gk")): d = pd.DataFrame([r for x in R for r in x[i]]); d.to_parquet(H / f"{n}.parquet"); print(n, len(d), flush=True)
