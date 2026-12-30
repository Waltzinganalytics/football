"""xDanger 3.1 xG (shot model, xg part, column m1) for every shot in the long read. Only reads the xDanger project; writes xd_shots.parquet here."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "2")
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); from extract import SRC, PLAYOFF
X = Path(os.environ.get("XDANGER_ROOT", "xdanger")); sys.path.insert(0, str(X / "src"))
SE = [("2. Bundesliga", s) for s in ("22-23", "23-24", "24-25", "25-26")] + [("Eredivisie", s) for s in ("25-26", "26-27")]
def one(k):
    from xdanger.ingest import impect; from xdanger.features import context, shots as fs; from xdanger.models import registry as reg; from xdanger.constants import league_of
    t = time.time(); comp = f"{k[0]} 20{k[1][:2]}-20{k[1][3:]}"; rows = []
    for f in sorted(SRC[k].glob("*.json")):
        if int(f.stem.split("_")[-1]) not in PLAYOFF: rows += impect.parse_match(f)[0]
    ev = pd.DataFrame(rows, columns=impect.COLS); del rows; ev["competition"] = comp; ctx = context.build_context(ev); m = reg.load("shot_model", "xg", "impect")
    s = fs.shot_rows(ctx, m["league_rates"]); s["xg"] = reg.score(m, s, "xg"); s["league"], s["season"] = k
    print(comp, "league known:", league_of(comp) in m["league_rates"], ev.match_id.nunique(), len(s), round(s.xg.sum(), 1), int(s.goal.sum()), f"{time.time() - t:.0f}s", flush=True)
    return s[["league", "season", "match_id", "idx", "squad_id", "player_name", "action", "phase", "x", "y", "goal", "xg", "impect_pxt"]]
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: D = pd.concat(ex.map(one, SE), ignore_index=True)
    D.to_parquet(H / "xd_shots.parquet", index=False)
    g = pd.read_parquet(X / "data/gold/impect/Eredivisie 2026-2027/shots.parquet")[["match_id", "idx", "m1"]].merge(D[(D.league == "Eredivisie") & (D.season == "26-27")], on=["match_id", "idx"], how="outer", indicator=True)
    b = g[g._merge == "both"]; print("vs gold", g._merge.value_counts().to_dict(), "max diff", (b.m1 - b.xg).abs().max())
    print(D[D.action.astype(str).str.contains("PEN")].groupby("action").xg.describe()); print(D.xg.isna().sum(), flush=True); os._exit(0)
