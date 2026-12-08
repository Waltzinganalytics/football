import json, glob, os, pandas as pd, numpy as np
pd.set_option("display.width",250)
G="lake/gold/impect/Eredivisie 2026-2027"
sh=pd.read_parquet(f"{G}/shots.parquet"); ac=pd.read_parquet(f"{G}/actions.parquet", columns=["player_id","player_name","squad_id","position"])
print(ac[ac.player_id.isin([112089,15814])].drop_duplicates("player_id"))
res=pd.read_csv("out/results.csv")
# goal timeline from json
rows=[]
for f in sorted(glob.glob("data/impect/Eredivisie 2026-2027/*.json")):
    d=json.load(open(f)); mid=int(f.rsplit('_',1)[1][:-5])
    sq=[s for s in dict.fromkeys(e['squadId'] for e in d) if s is not None][:2]
    for e in d:
        sc=None
        if e['actionType']=='GOAL': sc=e['squadId']
        if e['action']=='OWN_GOAL': sc=[s for s in sq if s!=e['squadId']][0]
        if sc: rows.append(dict(match_id=mid,period=e['periodId'],t=e['gameTime']['gameTimeInSec'],scorer=sc))
gl=pd.DataFrame(rows).sort_values(["match_id","period","t"])
gs=[]
for _,r in res.iterrows():
    g=gl[gl.match_id==r.match_id]; diff=0; led=False; trailed=False
    for s in g.scorer: diff+= 1 if s==r.squad_id else -1; led|=diff>0; trailed|=diff<0
    gs.append(dict(match_id=r.match_id,team=r.team,led=led,trailed=trailed,pts=r.pts))
gs=pd.DataFrame(gs)
gs["dropped_from_lead"]=np.where(gs.led,3-gs.pts,0); gs["won_from_behind"]=np.where(gs.trailed,gs.pts,0)
s=gs.groupby("team").agg(led=("led","sum"),dropped=("dropped_from_lead","sum"),comeback=("won_from_behind","sum")).sort_values("dropped",ascending=False); print(s)
s.to_csv("out/game_state.csv")
# transition share against
sa=sh.copy(); sa["trans"]=sa.phase.eq("ATTACKING_TRANSITION"); sa["sb"]=sa.phase.eq("SECOND_BALL")
t=sa.groupby("squad_against").agg(n=("m1","size"),trans=("trans","mean"),sb=("sb","mean"),
   g_trans=("goal",lambda x: x[sa.loc[x.index,"trans"]].sum()),xg_trans=("m1",lambda x: x[sa.loc[x.index,"trans"]].sum()))
print(t.sort_values("trans").round(3))
# trend: first 9 vs last 6
m=pd.read_csv("out/team_matches.csv"); f=m[m.team=="Feyenoord Rotterdam"].sort_values("date").reset_index(drop=True)
for a,b in [(0,9),(9,15),(10,15)]:
    x=f.iloc[a:b]; print(a,b,"pts/g",x.pts.mean().round(2),"xpts",x.xpts.mean().round(2),"axg",x.attack_xg.mean().round(2),"axga",x.attack_xg_against.mean().round(2),"axd",x.attack_xdanger.mean().round(2),"axda",x.attack_xdanger_against.mean().round(2),"gf",x.gf.mean().round(2),"ga",x.ga.mean().round(2))
# feyenoord own shots trend shots per match, xg per shot
o=sh[sh.squad_id==405].merge(f[["match_id"]].reset_index(),on="match_id")
print(o.groupby(o["index"]>=9).agg(n=("m1","size"),xgps=("m1","mean"),bigch=("m1",lambda x:(x>.3).sum())))
