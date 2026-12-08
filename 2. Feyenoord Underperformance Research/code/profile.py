import pandas as pd, numpy as np
pd.set_option("display.width",250)
X=pd.read_csv("out/attack_team_matches.csv")
X["cross_cmp_pct"]=X.cross_cmp/X.crosses.replace(0,np.nan)
X["aerial_pct"]=X.aerial_won/(X.aerial_won+X.aerial_lost)
X["aerial_f3_pct"]=X.aerial_won_f3/(X.aerial_won_f3+X.aerial_lost_f3).replace(0,np.nan)
X["xa_per_kp"]=X.xa/X.key_passes.replace(0,np.nan)
X["box_per_f3"]=X.box_entries/X.f3_entries
M=["key_passes","xa","xa_per_kp","crosses","cross_cmp_pct","cross_xa","through","through_xa","cutbacks","cutback_xa","f3_entries","f3_centre","f3_hs","f3_wide","box_entries","box_per_f3","z14_actions","z14_xd","hs_receptions","hs_xd","corners","sp_xg","sp_xd","sp_goals","sp_xg_against","sp_xd_against","sp_goals_against","aerial_won","aerial_pct","aerial_f3_pct"]
LOW={"sp_xg_against","sp_xd_against","sp_goals_against"}
agg={c:"mean" for c in M}
T=X.groupby("team").agg(agg)
for c in ["cross_cmp_pct","aerial_pct","aerial_f3_pct","xa_per_kp","box_per_f3"]:
    pass
F="Feyenoord Rotterdam"; f=X[X.team==F].sort_values("date")
p1,p2=f.iloc[:9],f.iloc[9:]
RAT={"cross_cmp_pct":("cross_cmp","crosses"),"aerial_pct":("aerial_won",None),"aerial_f3_pct":("aerial_won_f3",None),"xa_per_kp":("xa","key_passes"),"box_per_f3":("box_entries","f3_entries")}
def ratio(df,c):
    n,d=RAT[c]
    if c=="aerial_pct": return df.aerial_won.sum()/(df.aerial_won.sum()+df.aerial_lost.sum())
    if c=="aerial_f3_pct": return df.aerial_won_f3.sum()/(df.aerial_won_f3.sum()+df.aerial_lost_f3.sum())
    return df[n].sum()/df[d].sum()
for c in RAT: T[c]=X.groupby("team").apply(lambda g: ratio(g,c))
rows=[]
for c in M:
    r=T[c].rank(ascending=c in LOW).loc[F]
    rows.append(dict(metric=c,fey=T.loc[F,c],rank=int(r),league=T[c].mean(),first9=ratio(p1,c) if c in RAT else p1[c].mean(),last6=ratio(p2,c) if c in RAT else p2[c].mean()))
R=pd.DataFrame(rows); print(R.round(3).to_string()); R.to_csv("out/feyenoord_attack_profile.csv",index=False); T.to_csv("out/attack_team_avgs.csv")
