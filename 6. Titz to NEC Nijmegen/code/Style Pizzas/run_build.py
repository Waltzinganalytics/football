"""Playing style metrics (style_build.py, recovered WA definitions) for every team in both leagues, all seasons."""
import os, sys, json, gzip
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import style_build as sb
sys.path.insert(0, str(Path(__file__).parent.parent)); from extract import SRC, PLAYOFF
IN = ["Possession", "Long balls", "Deep circulation", "Wing play", "Crossing", "Field Tilt", "Verticality", "Pass completion", "Passes per possession", "Tempo", "Progressive passes", "Progressive carries", "Switches", "Box entries"]
OUT = ["Low Block", "High Press", "PPDA", "Def line height", "Def action height", "Counterpress", "Aerial share"]
if __name__ == "__main__":
    here = Path(__file__).parent; allm = []
    with Pool(6) as pool:
        for (lg, se), p in SRC.items():
            f = [str(x) for x in sorted(p.glob("*.json")) if int(x.stem.split("_")[-1]) not in PLAYOFF]
            d = pd.DataFrame([r for x in pool.imap_unordered(sb.match_rows, f, chunksize=8) for r in x]); d["Team"] = d.squad_id.map(sb.team_names(d)); d.insert(0, "season", se); d.insert(0, "league", lg); allm.append(d)
    D = pd.concat(allm, ignore_index=True); D["Points"] = np.select([D.Goals > D["Goals against"], D.Goals == D["Goals against"]], [3, 1], 0); D.drop(columns=["xG", "xG against", "Set piece xG", "xG per shot"], inplace=True); D.to_parquet(here / "style_per_match.parquet")
    k = ["league", "season", "Team"]; T = D.groupby(k)[IN + OUT].mean(); T["Matches"] = D.groupby(k).size(); T["Points"] = D.groupby(k).Points.sum()
    pc = T[IN + OUT].groupby(level=[0, 1]).rank(pct=True) * 100; inv = (-T[["PPDA"]]).groupby(level=[0, 1]).rank(pct=True) * 100; pc["PPDA"] = inv["PPDA"]
    T.to_csv(here / "style_team_season.csv"); pc.to_csv(here / "style_percentiles.csv")
    print(D.groupby(k[:2]).agg(m=("match_id", "nunique"), t=("Team", "nunique"), un=("Team", lambda s: s.isna().sum()))); print(T.groupby(level=[0, 1])[IN + OUT].mean().round(2).T.to_string())
    pick = [i for i in T.index if (i[2] in ("1 FC Magdeburg", "Hannover 96", "NEC Nijmegen")) and i[1] >= "22"]; print(T.loc[pick].round(2).T.to_string()); print(pc.loc[pick].round(0).astype(int).T.to_string())
    # check computed results against IMPECT's official ones
    raw = Path(os.environ.get("IMPECT_AGG", "impect_aggregated")); off = {}
    for i in (1391, 2113, 1401, 2141):
        for m in json.loads(gzip.open(raw / f"{i}/matches.json.gz").read()):
            g = m.get("goals") or {}; h, a = ((g.get(s) or {}).get("fullTime") for s in ("home", "away"))
            if h is not None: off[str(m["id"]), m["homeSquadId"]] = (h, a); off[str(m["id"]), m["awaySquadId"]] = (a, h)
    c = [(r.season, r.match_id, r.Team, (r.Goals, r._asdict() and 0)) for r in D.head(0).itertuples()]; bad = n = 0
    for mid, s, t, g, ga in zip(D.match_id, D.squad_id, D.Team, D.Goals, D["Goals against"]):
        if (str(mid), s) in off: n += 1; b = off[str(mid), s] != (g, ga); bad += b; b and bad < 12 and print("score differs", mid, t, g, ga, off[str(mid), s])
    print("scores checked", n, "different", bad)
