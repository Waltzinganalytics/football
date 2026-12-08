"""Attacking metrics per team-match from xDanger gold actions + raw IMPECT JSON duels.
Coordinates: IMPECT attacking frame, pitch 105 x 68, centre (0,0), attack towards +x."""
import json, glob, numpy as np, pandas as pd
G = "lake/gold/impect/Eredivisie 2026-2027"
RAW = "data/impect/Eredivisie 2026-2027"
a = pd.read_parquet(f"{G}/actions.parquet")
sh = pd.read_parquet(f"{G}/shots.parquet")
a = a.sort_values(["match_id", "period", "t", "idx"]).reset_index(drop=True)
names = dict(a.dropna(subset=["team"]).groupby("squad_id").team.first())
PASSLIKE = {"PASS", "CORNER", "FREE_KICK", "THROW_IN", "GOAL_KICK"}
BOX_X, BOX_Y = 36.0, 20.16
inbox = lambda x, y: (x >= BOX_X) & (y.abs() <= BOX_Y)

# ---- next event (same match) for reception labels
a["next_action"] = a.groupby("match_id").action.shift(-1)
a["next_type"] = a.groupby("match_id").action_type.shift(-1)
a["next_squad"] = a.groupby("match_id").squad_id.shift(-1)
p = a[a.action_type.isin(PASSLIKE)].copy()
done = (p.receiver_type == "TEAMMATE")
p["completed"] = done
# ---- definitions
p["op"] = p.set_piece == 0
op = p["op"]
p["is_cross"] = p.action.isin(["HIGH_CROSS", "LOW_CROSS"])
p["is_cutback"] = (p.x >= 47) & (p.y.abs() >= 5) & (p.y.abs() <= BOX_Y + 4) & (p.end_x < p.x - 1) & (p.end_x >= 36) & (p.end_y.abs() <= 11) & op & p.action.isin(["LOW_PASS", "LOW_CROSS"])
p["is_through"] = (op & p.action.isin(["LOW_PASS", "CHIPPED_PASS", "DIAGONAL_PASS"]) & (p.end_x - p.x >= 10) & (p.end_x >= 30)
                   & (p.end_y.abs() <= BOX_Y + 3) & (p.x < BOX_X) & done & p.next_action.isin(["AVAILABILITY_FDR", "AVAILABILITY_IN_THE_BOX"]))
# ---- shot assists: walk back from each shot within its possession
a_idx = a.set_index(["match_id", "idx"])
key = []
grp = {m: g for m, g in a.groupby("match_id")}
for _, s in sh.iterrows():
    g = grp[s.match_id]; pos = g.index[g.idx == s.idx]
    if not len(pos): continue
    i = pos[0] - 1
    while i >= g.index[0]:
        r = g.loc[i]
        if r.squad_id != s.squad_id or r.poss_id != s.poss_id: break
        if r.action_type in PASSLIKE:
            if r.player_id != s.player_id and s.t - r.t <= 10: key.append(dict(match_id=s.match_id, idx=r.idx, shot_idx=s.idx, xg=s.m1, xdanger=s.xdanger, goal=s.goal))
            break
        if r.action_type in ("RECEPTION", "DRIBBLE") and r.player_id == s.player_id: i -= 1; continue
        break
key = pd.DataFrame(key).drop_duplicates("idx" if False else ["match_id", "idx"])
p = p.merge(key, on=["match_id", "idx"], how="left")
p["key_pass"] = p.shot_idx.notna(); p[["xg", "xdanger", "goal"]] = p[["xg", "xdanger", "goal"]].fillna(0)
# ---- carries/passes: final third entries (open play, completed pass or dribble), lanes
mv = a[(a.action_type.isin(["PASS", "DRIBBLE"])) & (a.set_piece == 0)].copy()
mv["ok"] = np.where(mv.action_type == "PASS", mv.receiver_type == "TEAMMATE", mv.result == "SUCCESS")
mv["f3_entry"] = (mv.x < 17.5) & (mv.end_x >= 17.5) & mv.ok
mv["box_entry"] = ~inbox(mv.x, mv.y) & inbox(mv.end_x, mv.end_y) & mv.ok
def lane(y):
    ay = y.abs()
    return np.select([ay <= 9.16, ay <= BOX_Y, True], ["centre", "half-space", "wide"], "wide")
mv["entry_lane"] = lane(mv.end_y)
mv["start_lane"] = lane(mv.y)
# ---- zone 14 and half spaces (final third, open play, actions of team in possession)
op_a = a[(a.set_piece == 0) & (a.squad_id == a.att_squad_id)].copy()
op_a["z14"] = (op_a.x >= 17.5) & (op_a.x < BOX_X) & (op_a.y.abs() <= 11.33)
op_a["hs"] = (op_a.x >= 17.5) & (op_a.y.abs() > 9.16) & (op_a.y.abs() <= BOX_Y)
# ---- aerial duels from raw json (winner event carries duel.playerId = opponent)
du = []
for f in sorted(glob.glob(f"{RAW}/*.json")):
    d = json.load(open(f)); mid = int(f.rsplit("_", 1)[1][:-5])
    for e in d:
        if e.get("duel") and e["duel"].get("duelType") == "AERIAL_DUEL" and e["squadId"]:
            c = e["start"]["adjCoordinates"]
            du.append(dict(match_id=mid, idx=e["index"], squad_id=e["squadId"], player=(e.get("player") or {}).get("name"), x=c["x"], y=c["y"], action_type=e["actionType"], result=e["result"]))
du = pd.DataFrame(du)
# opponent of each team in match
pairs = a.groupby("match_id").squad_id.unique().apply(lambda v: [s for s in v if pd.notna(s)][:2])
opp = {(m, s): [o for o in v if o != s][0] for m, v in pairs.items() for s in v}
du["opp_id"] = [opp[(m, s)] for m, s in zip(du.match_id, du.squad_id)]
# ---- per team-match table
def tm(df, by, **aggs): return df.groupby(["match_id", by]).agg(**aggs)
T = []
T.append(tm(p[p.key_pass], "squad_id", key_passes=("idx", "size"), xa=("xg", "sum"), xa_xd=("xdanger", "sum"), assists_g=("goal", "sum")))
T.append(tm(p[p.is_cross & p.op], "squad_id", crosses=("idx", "size"), cross_cmp=("completed", "sum"), cross_kp=("key_pass", "sum"), cross_xa=("xg", "sum")))
T.append(tm(p[p.is_through], "squad_id", through=("idx", "size"), through_cmp=("completed", "sum"), through_kp=("key_pass", "sum"), through_xa=("xg", "sum")))
T.append(tm(p[p.is_cutback], "squad_id", cutbacks=("idx", "size"), cutback_cmp=("completed", "sum"), cutback_kp=("key_pass", "sum"), cutback_xa=("xg", "sum")))
T.append(tm(mv[mv.f3_entry], "squad_id", f3_entries=("idx", "size"), f3_centre=("entry_lane", lambda s: (s == "centre").sum()),
            f3_hs=("entry_lane", lambda s: (s == "half-space").sum()), f3_wide=("entry_lane", lambda s: (s == "wide").sum()),
            f3_dribble=("action_type", lambda s: (s == "DRIBBLE").sum())))
T.append(tm(mv[mv.box_entry], "squad_id", box_entries=("idx", "size"), box_from_hs=("start_lane", lambda s: (s == "half-space").sum())))
T.append(tm(op_a[op_a.z14], "squad_id", z14_actions=("idx", "size"), z14_xd=("xd_added", "sum")))
T.append(tm(op_a[op_a.hs], "squad_id", hs_actions=("idx", "size"), hs_xd=("xd_added", "sum")))
T.append(tm(op_a[op_a.hs & (op_a.action_type == "RECEPTION")], "squad_id", hs_receptions=("idx", "size")))
T.append(tm(op_a[op_a.z14 & (op_a.action_type == "RECEPTION")], "squad_id", z14_receptions=("idx", "size")))
sps = sh.assign(sp=sh.set_piece == 1)
T.append(tm(sps[sps.sp], "squad_id", sp_shots=("m1", "size"), sp_xg=("m1", "sum"), sp_xd=("xdanger", "sum"), sp_goals=("goal", "sum")))
T.append(tm(sps[~sps.sp], "squad_id", op_shots=("m1", "size"), op_xg=("m1", "sum"), op_xd=("xdanger", "sum"), op_goals=("goal", "sum")))
T.append(tm(a[a.action_type == "CORNER"], "squad_id", corners=("idx", "size")))
T.append(tm(du, "squad_id", aerial_won=("idx", "size")))
T.append(tm(du.assign(att=du.x >= 17.5)[lambda d: d.att], "squad_id", aerial_won_f3=("idx", "size")))
X = pd.concat(T, axis=1).fillna(0).reset_index().rename(columns={"level_1": "squad_id"})
# against columns: opponent's value
X["opp_id"] = [opp[(m, s)] for m, s in zip(X.match_id, X.squad_id)]
oppv = X.set_index(["match_id", "squad_id"])
for c in ["aerial_won", "sp_xg", "sp_xd", "sp_goals", "sp_shots", "op_xg", "crosses", "key_passes", "box_entries", "f3_entries", "z14_actions"]:
    X[c + "_against"] = [oppv[c].get((m, o), 0) for m, o in zip(X.match_id, X.opp_id)]
X["aerial_lost"] = X.aerial_won_against
# aerial lost in final third = opp wins in their own defensive third (x <= -17.5 in their frame)
lost_f3 = du[du.x <= -17.5].groupby(["match_id", "opp_id"]).size()
X["aerial_lost_f3"] = [lost_f3.get((m, s), 0) for m, s in zip(X.match_id, X.squad_id)]
X["team"] = X.squad_id.map(names); X["date"] = X.match_id.map(a.groupby("match_id").date.first())
X.to_csv("out/attack_team_matches.csv", index=False)
p.to_parquet("out/passes_tagged.parquet"); mv.to_parquet("out/moves_tagged.parquet"); du.to_parquet("out/aerials.parquet")
op_a[op_a.z14 | op_a.hs][["match_id", "squad_id", "x", "y", "action_type", "xd_added", "z14", "hs"]].to_parquet("out/zones.parquet")
print(X.shape); print(X.groupby("team")[["key_passes", "xa", "crosses", "through", "cutbacks", "f3_entries", "box_entries", "z14_actions", "hs_receptions", "sp_xg", "sp_xg_against", "aerial_won", "aerial_lost"]].mean().round(2).sort_values("xa", ascending=False).to_string())
