import pandas as pd, numpy as np
pd.set_option("display.width",250)
G="lake/gold/impect/Eredivisie 2026-2027"; OUT="out"
m=pd.read_csv(f"{OUT}/team_matches.csv"); sh=pd.read_parquet(f"{G}/shots.parquet")
F="Feyenoord Rotterdam"; FID=405
f=m[m.team==F][["date","opp","home","gf","ga","pts","xpts","attack_xg","attack_xg_against","attack_xdanger","attack_xdanger_against","p_win","p_draw","p_loss"]]
print(f.round(2).to_string())
# conceded shots
c=sh[sh.squad_against==FID].copy(); print("shots against",len(c),"goals",c.goal.sum(),"xg",c.m1.sum().round(2),"psxg",c.psxg.sum().round(2),"xgot",c.xgot.sum().round(2))
lg=sh.groupby("squad_against").agg(n=("m1","size"),g=("goal","sum"),xg=("m1","sum"),ps=("psxg","sum"),sot=("on_target","sum"))
lg["g_minus_ps"]=lg.g-lg.ps; lg["conv"]=lg.g/lg.n; lg["sot_rate"]=lg.sot/lg.n; lg["xg_per"]=lg.xg/lg.n; print(lg.round(3).sort_values("g_minus_ps").to_string())
print(c[c.goal==1][["date","minute","player_name","team","action","set_piece","phase","body_part","shot_dist","m1","xdanger","xgot","psxg","score_diff","rebound"]].round(2).to_string())
# goalkeepers faced
print(c.groupby("gk_id").agg(n=("m1","size"),sot=("on_target","sum"),g=("goal","sum"),ps=("psxg","sum")).round(2))
# by set piece / phase
for col in ["set_piece","phase"]:
    print(c.groupby(col).agg(n=("m1","size"),g=("goal","sum"),xg=("m1","sum"),ps=("psxg","sum")).round(2))
# own finishing
o=sh[sh.squad_id==FID]
print(o.groupby("player_name").agg(n=("m1","size"),g=("goal","sum"),xg=("m1","sum"),xgot=("xgot","sum")).assign(d=lambda d:d.g-d.xg).sort_values("xg",ascending=False).head(10).round(2))
