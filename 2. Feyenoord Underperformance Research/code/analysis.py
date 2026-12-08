import json, glob, os, collections, numpy as np, pandas as pd
from xdanger import attacks as A
G="lake/gold/impect/Eredivisie 2026-2027"
OUT="out"; os.makedirs(OUT,exist_ok=True)
sh=pd.read_parquet(f"{G}/shots.parquet"); ac=pd.read_parquet(f"{G}/actions.parquet")
names=dict(sh.groupby("squad_id").team.first()); names.update(dict(ac.dropna(subset=["team"]).groupby("squad_id").team.first()))
# real scores incl own goals
res=[]
for f in sorted(glob.glob("data/impect/Eredivisie 2026-2027/*.json")):
    d=json.load(open(f)); mid=int(f.rsplit('_',1)[1][:-5])
    sq=[s for s in dict.fromkeys(e['squadId'] for e in d) if s is not None][:2]
    g=collections.Counter()
    for e in d:
        if e['actionType']=='GOAL': g[e['squadId']]+=1
        if e['action']=='OWN_GOAL': g[[s for s in sq if s!=e['squadId']][0]]+=1
    for s in sq:
        o=[x for x in sq if x!=s][0]
        res.append(dict(match_id=mid,date=os.path.basename(f)[:10],squad_id=s,team=names[s],opp=names[o],gf=g[s],ga=g[o],home=names[s].split()[0] in os.path.basename(f)[11:].split('_vs_')[0]))
res=pd.DataFrame(res)
res["pts"]=np.select([res.gf>res.ga,res.gf==res.ga],[3,1],0)
att=A.attacks(sh); mt=A.matches(att)
m=res.merge(mt[["match_id","team","attacks","shots","xg_sum","attack_xg","attack_xdanger","follow_up","attack_xg_against","attack_xdanger_against","p_win","p_draw","p_loss","xpts"]],on=["match_id","team"],how="left")
m=m.fillna({c:0 for c in ["attacks","shots","xg_sum","attack_xg","attack_xdanger","follow_up","attack_xg_against","attack_xdanger_against"]})
m=m.sort_values(["team","date"]); m.to_csv(f"{OUT}/team_matches.csv",index=False)
# psxg faced, xgot
sh["is_goal"]=sh.goal
tp=sh.groupby("team").agg(npxg_shots=("m1","size"),xgot=("xgot","sum"),sot=("on_target","sum"),goals_shots=("goal","sum"))
tpa=sh.groupby("squad_against").agg(psxg_faced=("psxg","sum"),sot_faced=("on_target","sum"),goals_faced_shots=("goal","sum"))
tpa.index=[names.get(i,i) if not isinstance(i,str) else i for i in tpa.index]
t=m.groupby("team").agg(mp=("match_id","size"),W=("pts",lambda p:(p==3).sum()),D=("pts",lambda p:(p==1).sum()),L=("pts",lambda p:(p==0).sum()),
  pts=("pts","sum"),xpts=("xpts","sum"),gf=("gf","sum"),ga=("ga","sum"),shots=("shots","sum"),xg=("xg_sum","sum"),axg=("attack_xg","sum"),
  axd=("attack_xdanger","sum"),fu=("follow_up","sum"),axga=("attack_xg_against","sum"),axda=("attack_xdanger_against","sum"))
t=t.join(tp).join(tpa)
t["xgd"]=t.axg-t.axga; t["xdd"]=t.axd-t.axda; t["luck"]=t.pts-t.xpts
t=t.sort_values("pts",ascending=False); t["pos"]=range(1,len(t)+1); t["xpos"]=t.xpts.rank(ascending=False).astype(int); t["xdpos"]=t.xdd.rank(ascending=False).astype(int)
pd.set_option("display.width",250); print(t.round(2).to_string())
t.to_csv(f"{OUT}/team_table.csv")
att.to_parquet(f"{OUT}/attacks.parquet"); res.to_csv(f"{OUT}/results.csv",index=False)
print(sh.columns.tolist()[-12:], sh.squad_against.head(3).tolist())
