"""Long read, section 3: where every Eredivisie team has the ball (6 x 5 zones), per match, 25/26 and 26/27."""
import sys, json, os
from pathlib import Path
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent.parent)); from extract import SRC, PLAYOFF
def one(a):
    k, f = a; mid = int(f.stem.split("_")[-1])
    if mid in PLAYOFF: return []
    Z = defaultdict(Counter); W = Counter()
    for e in json.load(open(f)):
        c = (e.get("start") or {}).get("adjCoordinates") or {}
        if e.get("squadId") is None or e["actionType"] not in ("PASS", "DRIBBLE", "SHOT") or c.get("x") is None: continue
        Z[e["squadId"]][min(max(int((c["x"] + 52.5) / 17.5), 0), 5), min(max(int((c["y"] + 34) / 13.6), 0), 4)] += 1
        p = (e.get("player") or {}).get("positionSide")
        if p in ("LEFT", "RIGHT"): W[p, "n"] += 1; W[p, "y"] += c["y"]
    return [dict(season=k[1], match=mid, squadId=s, zx=z[0], zy=z[1], n=n) for s, c in Z.items() for z, n in c.items()] + [dict(season="side", match=0, squadId=0, zx=0 if p == "LEFT" else 1, zy=0, n=W[p, "y"]) for p in ("LEFT", "RIGHT")]
if __name__ == "__main__":
    jobs = [(k, f) for k, p in SRC.items() if k[1] in ("25-26", "26-27") and "2026" in str(p) and "Eredivisie" in str(p) for f in sorted(p.glob("*.json"))]; print(len(jobs))
    with ProcessPoolExecutor(6) as ex: D = pd.DataFrame([r for x in ex.map(one, jobs, chunksize=15) for r in x])
    print("mean side of LEFT players > 0 means +y is left:", D[D.season == "side"].groupby("zx").n.sum().to_dict()); D = D[D.season != "side"]; D.to_parquet(Path(__file__).parent / "zones.parquet"); print(D.groupby("season").match.nunique())
