"""Pitch data for the map visuals. adjCoordinates in metres, own team attacks +x, +y = left. Writes mp_events, mp_press, mp_entries parquet."""
import sys, json, os, time
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); from extract import SRC, PLAYOFF
C = lambda e, k: ((e.get(k) or {}).get("adjCoordinates") or {}); B = lambda v, a, w, n: min(max(int((v + a) / w), 0), n - 1)
FOC = {("Eredivisie", "25-26"): "NEC_Nij", ("Eredivisie", "26-27"): "NEC_Nij", ("2. Bundesliga", "25-26"): "Hannover_96"}
def one(a):
    (lg, se), f = a; mid = int(f.stem.split("_")[-1])
    if mid in PLAYOFF: return [], [], []
    ev = json.load(open(f)); ids = [s for s, _ in Counter(e["squadId"] for e in ev if e.get("squadId")).most_common(2)]; pr = Counter(); en = Counter(); E = []; foc = FOC[lg, se] in f.name
    for e in ev:
        s, at, c, c2 = e.get("squadId"), e["actionType"], C(e, "start"), C(e, "end"); x, y, x2, y2 = c.get("x"), c.get("y"), c2.get("x"), c2.get("y")
        if s not in ids or x is None: continue
        o = ids[1 - ids.index(s)]; ok = e.get("result") == "SUCCESS"; pp = e.get("pressingPlayerId"); p = e.get("player") or {}
        if pp: pr[o, B(-x, 52.5, 17.5, 6), B(-y, 34, 13.6, 5)] += 1            # pressing side's own direction of play
        if at in ("PASS", "DRIBBLE") and ok and x2 is not None and x < 17.5 <= x2 and e.get("phase") in ("IN_POSSESSION", "ATTACKING_TRANSITION", "SECOND_BALL"): en[s, at, "L" if y2 > 11.33 else "R" if y2 < -11.33 else "C"] += 1
        if foc: E.append((lg, se, mid, s, p.get("id"), p.get("name"), p.get("position"), p.get("positionSide"), at, e.get("action"), e.get("phase"), ok, x, y, x2, y2, ((e.get("pass") or {}).get("receiver") or {}).get("playerId"), ((e.get("pass") or {}).get("receiver") or {}).get("type"), pp, e["gameTime"]["gameTimeInSec"], e["periodId"], e.get("sequenceIndex"), (e.get("formation") or {}).get("team")))
    k = dict(league=lg, season=se, match=mid); return E, [dict(k, squadId=q[0], zx=q[1], zy=q[2], n=v) for q, v in pr.items()], [dict(k, squadId=q[0], how=q[1], lane=q[2], n=v) for q, v in en.items()]
if __name__ == "__main__":
    t = time.time(); J = [(k, f) for k in FOC for f in sorted(SRC[k].glob("*.json"))]
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(one, J, chunksize=8))
    E = pd.DataFrame([r for a in R for r in a[0]], columns="league season match squadId pid player pos side type action phase ok x y x2 y2 rec rectype presser t period seq formation".split()); E.to_parquet(H / "mp_events.parquet"); PR = pd.DataFrame([r for a in R for r in a[1]]); PR.to_parquet(H / "mp_press.parquet"); EN = pd.DataFrame([r for a in R for r in a[2]]); EN.to_parquet(H / "mp_entries.parquet")
    print(len(J), f"{time.time() - t:.0f}s", len(E)); pd.set_option("display.width", 220)
    for lg, se, q in (("Eredivisie", "26-27", 814), ("2. Bundesliga", "25-26", 45)):
        d = E[(E.league == lg) & (E.season == se)]; print(lg, d.match.nunique(), d.squadId.value_counts().head(2).to_dict()); d = d[d.squadId == q]
        print(d.groupby(["pos", "side"], dropna=False).agg(n=("x", "size"), x=("x", "mean"), y=("y", "mean"), top=("player", lambda v: v.value_counts().head(3).to_dict())).query("n>150").round(1).to_string()); print(d.formation.value_counts(normalize=True).head(5).round(2).to_dict()); print("press types", d[d.presser.notna()].type.value_counts().head(6).to_dict())
    for D, n in ((PR, "press"), (EN, "entries")):
        g = D.groupby(["league", "season", "match", "squadId"]).n.sum().groupby(level=[0, 1, 3]).mean(); r = g.groupby(level=[0, 1]).rank(ascending=False)
        for k in ((("Eredivisie", "25-26", 814)), ("Eredivisie", "26-27", 814), ("2. Bundesliga", "25-26", 45)): print(n, k, round(g[k], 1), "rank", r[k], "avg", round(g.loc[k[:2]].mean(), 1))
    print(EN.groupby(["league", "season", "squadId", "lane"]).n.sum().unstack().loc[[("Eredivisie", "26-27", 814), ("2. Bundesliga", "25-26", 45), ("Eredivisie", "25-26", 814)]], flush=True); os._exit(0)
