"""One row per team per match, from raw IMPECT events. adjCoordinates: metres, own team attacks +x, +y = left."""
import json, os, re, sys, time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
R = Path(os.environ.get("IMPECT_ROOT", "impect_data")); HERE = Path(__file__).parent
SRC = {("2. Bundesliga", s): R / f"Multiple Seasons/2_Bundesliga_{s}_{i}/events" for s, i in
       {"21-22": 379, "22-23": 495, "23-24": 705, "24-25": 1005, "25-26": 1391, "26-27": 2113}.items()}
SRC |= {("Eredivisie", "25-26"): R / "Eredivisie 2025-2026", ("Eredivisie", "26-27"): R / "Eredivisie 2026-2027"}
PLAYOFF = {262387, 262388, 263963}                       # Eredivisie European play-offs, not league matches
PASSES = {"LOW_PASS", "CHIPPED_PASS", "SHORT_AERIAL_PASS", "DIAGONAL_PASS", "HIGH_CROSS", "LOW_CROSS", "HEADER"}
CROSS = {"HIGH_CROSS", "LOW_CROSS"}; REGAIN = {"INTERCEPTION", "LOOSE_BALL_REGAIN"}
DEF = {"INTERCEPTION", "GROUND_DUEL", "FOUL", "BLOCK"}

def xy(e, k):
    c = ((e.get(k) or {}).get("adjCoordinates") or {}); return c.get("x"), c.get("y")

def one(a):
    (lg, se), f = a; ev = json.load(open(f)); d, h, aw, mid = re.match(r"(.{10})_(.+)_vs_(.+)_(\d+)$", f.stem).groups()
    if int(mid) in PLAYOFF: return []
    # which squadId is home: goalkeeper-independent, solved later through the most frequent id per name
    ids = [s for s, _ in Counter(e["squadId"] for e in ev if e.get("squadId")).most_common(2)]
    T = {s: Counter() for s in ids}; F = {s: Counter() for s in ids}; Z = {s: Counter() for s in ids}; seqp = {s: Counter() for s in ids}; lastloss = {}
    prev = None
    for e in ev:
        s = e.get("squadId")
        if s not in T: continue
        t, o = T[s], T[ids[1] if s == ids[0] else ids[0]]; at, ac = e["actionType"], e["action"]; x, y = xy(e, "start"); x2, y2 = xy(e, "end"); ph = e.get("phase")
        tm = e["gameTime"]["gameTimeInSec"]; fo = (e.get("formation") or {}).get("team"); F[s][fo] += 1
        if at == "PASS" and x is not None:
            t["pass"] += 1; dist = (e.get("pass") or {}).get("distance"); seqp[s][e["sequenceIndex"]] += 1
            gk = (e.get("player") or {}).get("position") == "GOALKEEPER"; t["gkpass"] += gk
            if ac != "HEADER" and dist is not None:
                t["fpass"] += 1; t["long"] += dist >= 30 and ac not in CROSS; t["dist"] += dist
                if x2 is not None and ac not in CROSS: t["fwd"] += x2 - x; t["fwdden"] += dist
            t["switch"] += ac == "DIAGONAL_PASS"; t["cross"] += ac in CROSS; t["oppHalfPass"] += x > 0
            if x < 10.5: t["buildpass"] += 1             # for the opponent's PPDA (own 60% of the pitch)
        if at == "GOAL_KICK" and x2 is not None: t["gk"] += 1; t["gkshort"] += x2 < -21; t["gkx"] += x
        if at == "DRIBBLE" and x is not None:
            dd = (e.get("dribble") or {}); t["drib"] += 1; t["dribm"] += ((x2 - x) ** 2 + (y2 - y) ** 2) ** .5 if x2 is not None else 0; t["dribv4"] += dd.get("distance") or 0; t["type_" + str(dd.get("type"))] += 1
        if at in ("PASS", "RECEPTION", "DRIBBLE") and x is not None and x > 17.5:
            t["ft"] += 1; t["ftwide"] += abs(y) > 20.16; Z[s][(int((x - 17.5) // 11.667), min(4, int((y + 34) // 13.6)))] += 1
        if at in DEF and x is not None and x > -10.5: t["defhigh"] += 1
        if (at in REGAIN) and x is not None:
            t["reg"] += 1; t["regx"] += x; t["regx2"] += x > 17.5
        if at == "CLEARANCE" and x is not None: t["cl"] += 1; t["clx"] += x
        if at == "SHOT":
            t["shot"] += 1; t["shot_" + str(ph)] += 1; t["shotd"] += (e.get("shot") or {}).get("distance") or 0; o["shotag"] += 1
        if at == "GOAL": t["goal"] += 1
        # counterpress: ball won back within 5 seconds of a failed pass or dribble in the opponent half
        if at in ("PASS", "DRIBBLE") and e.get("result") == "FAIL" and x2 is not None and x2 > 0: lastloss[s] = (e["periodId"], tm + (e.get("duration") or 0)); t["loss"] += 1
        elif at in REGAIN or at == "GROUND_DUEL" and e.get("result") == "SUCCESS":
            l = lastloss.pop(s, None)
            if l and l[0] == e["periodId"] and tm - l[1] <= 5: t["cp"] += 1
    out = []
    for i, s in enumerate(ids):
        q = ids[1 - i]; r = dict(league=lg, season=se, match=int(mid), date=d, home=h, away=aw, squadId=s, opp=q, **T[s]); r["opp_pass"] = T[q]["pass"]; r["opp_buildpass"] = T[q]["buildpass"]
        r["seqs"] = sum(1 for v in seqp[s].values() if v >= 1); r["seq6"] = sum(v >= 6 for v in seqp[s].values())
        fm = {k: v for k, v in F[s].items() if k and k != "UNKNOWN"}; r["formEv"] = sum(fm.values()); r["back5"] = sum(v for k, v in fm.items() if k.startswith("5")); r["formations"] = json.dumps(fm); r["zones"] = json.dumps({f"{a}_{b}": v for (a, b), v in Z[s].items()})
        out.append(r)
    return out

if __name__ == "__main__":
    t0 = time.time(); jobs = [(k, f) for k, p in SRC.items() for f in sorted(p.glob("*.json"))]
    with ProcessPoolExecutor(6) as ex: rows = [r for x in ex.map(one, jobs, chunksize=20) for r in x]
    D = pd.DataFrame(rows).fillna(0)
    nm = defaultdict(Counter)
    for r in rows: nm[r["league"], r["season"], r["squadId"]].update([r["home"], r["away"]])
    D["team"] = [nm[k].most_common(1)[0][0] for k in zip(D.league, D.season, D.squadId)]
    D["side"] = ["H" if a == b else "A" if a == c else "?" for a, b, c in zip(D.team, D.home, D.away)]
    D.to_parquet(HERE / "team_match.parquet"); print(len(jobs), "files", len(D), "rows", round(time.time() - t0), "s")
    print(D.groupby(["league", "season"]).agg(m=("match", "nunique"), teams=("team", "nunique"), bad=("side", lambda s: (s == "?").sum()), gkx=("gkx", "sum"), gk=("gk", "sum"), clx=("clx", "sum"), cl=("cl", "sum"), goals=("goal", "sum"), shots=("shot", "sum")).assign(gkx=lambda d: d.gkx / d.gk, clx=lambda d: d.clx / d.cl))
    print({c: int(D[c].sum()) for c in D if c.startswith(("type_", "shot_"))}); print(D[["cp", "loss", "reg", "defhigh", "opp_buildpass"]].mean())
    for t, n in (("1_FC_Magdeburg", "Titz"), ("Hannover_96", "Titz"), ("NEC_Nijmegen", "Schreuder")): print(D[D.team == t].groupby("season").agg(m=("match", "count"), first=("date", "min"), last=("date", "max")))
