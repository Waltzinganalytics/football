"""Goals and shots for/against by phase, per team per match, from raw IMPECT events (same files as extract.py)."""
import sys,json,re
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
sys.path.insert(0,str(Path(__file__).parent.parent)); from extract import SRC,PLAYOFF
def one(a):
    (lg,se),f=a; mid=int(f.stem.split("_")[-1])
    if mid in PLAYOFF: return []
    ev=json.load(open(f)); ids=[s for s,_ in Counter(e["squadId"] for e in ev if e.get("squadId")).most_common(2)]; T={s:Counter() for s in ids}
    for e in ev:
        s=e.get("squadId"); at=e["actionType"]
        if s not in T: continue
        o=ids[1-ids.index(s)]; p=e.get("phase")
        if at=="SHOT":
            g=e.get("result")=="SUCCESS"; pen=e.get("action")=="PENALTY_KICK" or "PENALTY" in str(e.get("action")); p="PENALTY" if pen else p
            c=(e["start"].get("adjCoordinates") or {}); box=c.get("x") is not None and c["x"]>=36 and abs(c["y"])<=20.16
            for t,k in ((s,"f"),(o,"a")):
                T[t][k+"_shot"]+=1;T[t][k+"_box"]+=box;T[t][k+"_goal"]+=g;T[t][k+"_shot_"+str(p)]+=1;T[t][k+"_goal_"+str(p)]+=g
        if at=="OWN_GOAL": T[s]["a_goal"]+=1;T[s]["a_own"]+=1;T[o]["f_goal"]+=1;T[o]["f_own"]+=1
        # losses in own half
        if at in("PASS","DRIBBLE") and e.get("result")=="FAIL":
            c=(e["start"].get("adjCoordinates") or {})
            if c.get("x") is not None and c["x"]<-17.5: T[s]["loss_own3"]+=1
    return [dict(league=lg,season=se,match=mid,squadId=s,**T[s]) for s in ids]
if __name__=="__main__":
    jobs=[(k,f) for k,p in SRC.items() for f in sorted(p.glob("*.json"))]
    with ProcessPoolExecutor(6) as ex: D=pd.DataFrame([r for x in ex.map(one,jobs,chunksize=20) for r in x]).fillna(0)
    S=pd.read_parquet(Path(__file__).parent.parent/"Style Pizzas/style_per_match.parquet")
    S["match"]=S.match_id.astype(int);D=D.merge(S[["league","season","match","squad_id","Team","date","Goals","Goals against","Points","home","away"]],left_on=["league","season","match","squadId"],right_on=["league","season","match","squad_id"])
    print(len(D),"goal mismatches",((D.f_goal!=D.Goals)|(D.a_goal!=D["Goals against"])).sum()); D.to_parquet(Path(__file__).parent/"perf.parquet")
