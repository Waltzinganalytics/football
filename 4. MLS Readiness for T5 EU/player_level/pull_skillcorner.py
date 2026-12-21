"""SkillCorner physical, season aggregates per player x team x position group, MLS vs Top 5.
A: v3, possession all/tip/otip, per 90 and per 30 min out of possession.  B: v4 phase splits (defending phases)."""
import os, sys, json, time, requests, pandas as pd
sys.path.insert(0, os.path.expanduser("~/Downloads/03 Apps & Agents/WA Scouting DB 26-27"))
from wadb.config import credential
TOK = credential("skillcorner")["token"]; B = "https://skillcorner.com/api/physical/"
ED = {1091: ("MLS", "2025"), 1393: ("MLS", "2026"),
      1198: ("Premier League", "2025/26"), 1217: ("LaLiga", "2025/26"), 1199: ("Serie A", "2025/26"),
      1233: ("Bundesliga", "2025/26"), 1232: ("Ligue 1", "2025/26"),
      1729: ("Premier League", "2026/27"), 1585: ("LaLiga", "2026/27"), 1635: ("Serie A", "2026/27"),
      1608: ("Bundesliga", "2026/27"), 1599: ("Ligue 1", "2026/27")}
GB = "player,team,competition,season,position_group"
QUERIES = {
    "poss": dict(possession="all,tip,otip", average_per="p90,p30otip,p30tip"),
    "phase": dict(data_version="4.0", phase="all,highblock,mediumblock,lowblock,defendingtransition,defendingdirectplay",
                  average_per="p90,p5phase"),
}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skillcorner")

def get_all(params):
    url, p, out = B, params, []
    while url:
        for a in range(5):
            r = requests.get(url, params=p, timeout=300)
            if r.status_code == 429: time.sleep(5 * (a + 1)); continue
            r.raise_for_status(); break
        j = r.json(); out += j["results"]; url, p = j.get("next"), None
        if url and "token=" not in url: p = {"token": TOK}
    return out

for q, extra in QUERIES.items():
    if q in sys.argv[2:] or (len(sys.argv) > 1 and q not in sys.argv[1:]): continue
    rows = []
    for ed, (lg, ss) in ED.items():
        base = {"token": TOK, "competition_edition": ed, "group_by": GB, "response_format": "json", **extra}
        if extra.get("data_version") != "4.0": base["physical_check_passed"] = "true"
        res = get_all(base)
        for r in res: r["lg"], r["ss"] = lg, ss
        rows += res; print(q, lg, ss, len(res), flush=True)
    pd.DataFrame(rows).to_parquet(os.path.join(OUT, f"physical_{q}.parquet"), index=False)
