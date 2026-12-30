import sys; sys.argv=["x"]
from maps import *
pd.set_option("display.width",230); pd.set_option("display.max_columns",30)
T=pd.read_parquet(LR/"mp_events.parquet")
# set pieces per team
S=XS.merge(XS.groupby(["league","season","match_id"]).squad_id.unique().rename("ids"),on=["league","season","match_id"]); S["opp"]=[next((i for i in a if i!=q),None) for a,q in zip(S.ids,S.squad_id)]
nm=PA.groupby("squadId").Team.agg(lambda v:v.mode().iat[0]).to_dict(); M_=PA.groupby(["league","season","squadId"]).match.nunique()
print(S.phase.value_counts()); sp=S[(S.phase=="SET_PIECE")&~S.action.astype(str).str.contains("PENALTY")]
f=sp.groupby(["league","season","squad_id"]).agg(xf=("xg","sum"),gf=("goal","sum"),nf=("xg","size")); a=sp.groupby(["league","season","opp"]).agg(xa=("xg","sum"),ga=("goal","sum"),na=("xg","size")); a.index=a.index.set_names("squad_id",level=2); D=f.join(a); D["m"]=[M_.get((l,s,int(q)),np.nan) for l,s,q in D.index]
for c in ("xf","xa","nf","na"): D[c+"m"]=D[c]/D.m
K=[("2. Bundesliga","22-23",None),]; ids={v:k for k,v in nm.items()}
KY=[("2. Bundesliga",q,ids[MG]) for q in ("22-23","23-24","24-25")]+[HN_,("Eredivisie","25-26",814),NE_]
rk=D.groupby(level=[0,1])[["xfm","xam"]].rank(ascending=False).add_prefix("rk_"); print(D.join(rk).loc[KY].round(2).to_string()); print(D.groupby(level=[0,1])[["xfm","xam"]].mean().round(2)); D.to_parquet(LR/"sp_team.parquet")
# corners
c=EV[EV.type=="CORNER"]; print(c.groupby(["league","season","squadId"]).size().loc[[HN_,("Eredivisie","25-26",814),NE_]], c.action.value_counts()); q=c[c.squadId==814]; print(q.groupby(["season","player"]).size().sort_values().tail(6)); print("short share", {k:round(((g.x2-g.x)**2+(g.y2-g.y)**2).pow(.5).lt(18).mean(),2) for k,g in c[c.squadId.isin([814,45])].groupby(["season","squadId"])})
# rolling xg
R=XS[(XS.league=="Eredivisie")].groupby(["match_id","squad_id"]).xg.sum().unstack(); 
# regains
rg=EV[EV.type.isin(["INTERCEPTION","LOOSE_BALL_REGAIN"])]; print(T[T.type.isin(["INTERCEPTION","LOOSE_BALL_REGAIN"])].groupby(["type","ok"]).size()); 
for k in (HN_,("Eredivisie","25-26",814),NE_): g=rg[(rg.league==k[0])&(rg.season==k[1])&(rg.squadId==k[2])]; print("regain",k,round(len(g)/g.match.nunique(),1),"opp half",round(100*(g.x>0).mean(),1),"final third",round(100*(g.x>17.5).mean(),1), round((g.x>17.5).sum()/g.match.nunique(),1))
# shots conceded
for s_ in ("25-26","26-27"): g=S[(S.opp==814)&(S.season==s_)&(S.league=="Eredivisie")]; n=g.match_id.nunique(); print("conc",s_,round(len(g)/n,1),"box",round(100*((g.x>=36)&(g.y.abs()<=20.16)).mean(),1),"xg/shot",round(g.xg.mean(),3),"big>=.3",round((g.xg>=.3).sum()/n,2),int(g.goal.sum()))
# crosses
for k in (HN_,NE_): g=EV[(EV.league==k[0])&(EV.season==k[1])&(EV.squadId==k[2])&(EV.type=="PASS")&EV.action.isin(["HIGH_CROSS","LOW_CROSS"])]; print("cross",k,round(len(g)/g.match.nunique(),1),"ok",round(100*g.ok.mean(),1),"left",round(100*(g.y>0).mean(),1),g.player.value_counts().head(5).to_dict(),"low",round((g.action=="LOW_CROSS").mean(),2))
# gk
for k,p in ((HN_,"Nahuel Noll"),(NE_,"Gonzalo Crettaz")): g=EV[(EV.season==k[1])&(EV.squadId==k[2])&(EV.player==p)&(EV.type=="PASS")]; d_=np.hypot(g.x2-g.x,g.y2-g.y); print(p,len(g),g.match.nunique(),"ok",round(100*g.ok.mean(),1),"long>=30",round(100*(d_>=30).mean(),1),"short ok",round(100*g.ok[d_<30].mean(),1),"long ok",round(100*g.ok[d_>=30].mean(),1))
# players
for p in ("Tjaronn Chery","Dušan Tadić","Daisuke Yokota","Jannik Rochelt"):
    g=EV[(EV.player.replace("Dusan Tadic","Dušan Tadić")==p)&EV.season.isin(["26-27","25-26"])]
    for s_,h in g.groupby("season"): u=h[(h.type.isin(["PASS","RECEPTION","DRIBBLE","SHOT"]))]; print(p,s_,h.match.nunique(),len(u),"wide",round(100*(u.y.abs()>20.16).mean(),1),"halfspace/centre ft",round(100*((u.x>17.5)&(u.y.abs()<=20.16)).mean(),1),"mean|y|",round(u.y.abs().mean(),1),"side",round(u.y.mean(),1), "shots",(h.type=="SHOT").sum())
# CB progressive
for p in ("Ahmetcan Kaplan","Tobias Storm","Deveron Fonville","Darko Nejašmić","Perr Schuurs","Philippe Sandler"):
    g=NV[(NV.player==p)&(NV.type=="PASS")&NV.x2.notna()]; pr=g.ok&((np.hypot(52.5-g.x,g.y)-np.hypot(52.5-g.x2,g.y2))>=10); print(p,g.match.nunique(),len(g),"prog ok",pr.sum(),"per100",round(100*pr.sum()/len(g),1),"ok",round(100*g.ok.mean(),1))
# timing of goals
gA=S[(S.league=="Eredivisie")&(S.goal==1)]; 
sys.stdout.flush(); os._exit(0)
