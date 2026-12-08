import pandas as pd, numpy as np
from wa import G, SP
a = pd.read_parquet(G + "/actions.parquet", columns=["match_id", "squad_id", "action_type", "action", "x", "y", "end_x", "end_y", "pressure", "result", "set_piece", "phase"])
p = a[a.action_type == "PASS"].copy()
p["ok"] = p.result.eq("SUCCESS"); p["prs"] = p.pressure.fillna(0) > 0; p["f3"] = p.x >= 17.5
p["dx"] = p.end_x - p.x
g = p.groupby(["match_id", "squad_id"])
d = pd.DataFrame({"passes": g.size(), "f3_passes": g.f3.sum(), "prs_share": g.prs.mean(),
                  "prs_cmp": p[p.prs].groupby(["match_id", "squad_id"]).ok.mean(), "cmp": g.ok.mean()})
f3 = p[p.f3 & (p.set_piece == 0)]
gf = f3.groupby(["match_id", "squad_id"])
d["f3_fwd"] = gf.apply(lambda x: (x.dx > 5).mean()); d["f3_back"] = gf.apply(lambda x: (x.dx < -5).mean())
d = d.reset_index()
tot = d.groupby("match_id")[["passes", "f3_passes"]].transform("sum")
d["poss"] = d.passes / tot.passes; d["tilt"] = d.f3_passes / tot.f3_passes
rec = a[a.action_type.isin(["INTERCEPTION", "LOOSE_BALL_REGAIN"])].groupby(["match_id", "squad_id"]).x.agg(["mean", "size"]).rename(columns={"mean": "rec_x", "size": "recoveries"}).reset_index()
d = d.merge(rec, on=["match_id", "squad_id"], how="left")
dr = a[(a.action_type == "DRIBBLE") & (a.x >= 17.5)]
d = d.merge(dr.groupby(["match_id", "squad_id"]).size().rename("f3_dribbles").reset_index(), on=["match_id", "squad_id"], how="left")
# opponent id
opp = d[["match_id", "squad_id"]].merge(d[["match_id", "squad_id"]], on="match_id"); opp = opp[opp.squad_id_x != opp.squad_id_y].rename(columns={"squad_id_x": "squad_id", "squad_id_y": "opp_id"})
d = d.merge(opp, on=["match_id", "squad_id"])
d.to_csv(SP + "/q_team_match.csv", index=False); print(d.shape); print(d[d.squad_id == 405].round(3).head())
