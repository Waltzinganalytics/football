"""Refresh IMPECT player KPIs for the Top 5 26/27 iterations (credentials read from the existing notebook, never printed)."""
import json, os, re, sys, requests, pandas as pd
NB = os.path.expanduser("~/Event data/IMPECT/IMPECT_kpis_season_2026.ipynb")
src = "".join("".join(c["source"]) + "\n" for c in json.load(open(NB))["cells"] if c["cell_type"] == "code")
cfg = src[: src.find("# ── 1. Authenticate")]
auth_block = src[src.find("resp = requests.post(AUTH_URL"): src.find("resp.raise_for_status()", src.find("resp = requests.post(AUTH_URL"))]
ns = {"requests": requests, "re": re, "os": os, "pd": pd}
exec(cfg, ns); exec(auth_block, ns)
resp = ns["resp"]; resp.raise_for_status()
H = {"Authorization": f"Bearer {resp.json()['access_token']}"}
BASE = ns["BASE_URL"]
get = lambda u: (lambda r: (r.raise_for_status(), r.json()["data"])[1])(requests.get(BASE + u, headers=H, timeout=120))
kpi_names = {k["id"]: k["name"] for k in get("/kpis")}
ITS = {1864: "MLS", 2108: "Premier League", 2110: "LaLiga", 2111: "Serie A", 2109: "Bundesliga", 2112: "Ligue 1"}
OUT = os.path.join(os.path.dirname(__file__), "impect")
for it, lg in ITS.items():
    squads = {s["id"]: s["name"] for s in get(f"/iterations/{it}/squads")}
    info = pd.json_normalize(get(f"/iterations/{it}/players"))[["id", "firstname", "lastname", "commonname", "birthdate"]].rename(columns={"id": "playerId"})
    rows = []
    for sid, sn in squads.items():
        for r in get(f"/iterations/{it}/squads/{sid}/player-kpis"):
            d = {k: v for k, v in r.items() if not isinstance(v, (list, dict))}
            d.update(squadId=sid, squadName=sn)
            for k in r.get("kpis", []):
                d[kpi_names.get(k["kpiId"], f"kpi_{k['kpiId']}")] = k["value"]
            rows.append(d)
    df = info.merge(pd.DataFrame(rows), on="playerId", how="right")
    df.to_parquet(os.path.join(OUT, f"{lg}.parquet"), index=False)
    print(lg, len(df), "players, max matchShare", round(df.matchShare.max(), 1), flush=True)
