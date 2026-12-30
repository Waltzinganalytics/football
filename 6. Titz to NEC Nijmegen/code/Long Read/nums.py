from titz import *
import collections
TM_ = pd.read_parquet(H.parent / "team_match.parquet"); TM_["match"] = TM_.match.astype(int)
PA = pd.read_parquet(H.parent / "Article/perf.parquet"); SA = pd.read_parquet(H.parent / "Style Pizzas/style_per_match.parquet"); SA["match"] = SA.match_id.astype(int)
A = PA.merge(TM_.drop(columns=[c for c in TM_.columns if c in PA.columns and c not in ("match", "squadId")] + ["team"], errors="ignore"), on=["match", "squadId"]).merge(SA.drop(columns=[c for c in SA.columns if c in PA.columns and c != "match"], errors="ignore"), left_on=["match", "squadId"], right_on=["match", "opp_squad_id"], how="left", suffixes=("", "_opp")) if False else PA.merge(TM_[["match", "squadId", "gk", "gkshort", "back5", "formEv", "switch", "cross", "formations"]], on=["match", "squadId"])
S5 = [(MG, "22-23"), (MG, "23-24"), (MG, "24-25"), (HA_, "25-26"), (NC, "25-26"), (NC, "26-27")]
G = A.groupby(["league", "season", "Team"]).agg(gk=("gk", "sum"), gks=("gkshort", "sum"), b5=("back5", "sum"), fe=("formEv", "sum"), ta=("a_shot_ATTACKING_TRANSITION", "mean"), tg=("a_goal_ATTACKING_TRANSITION", "sum"), ga=("a_goal", "sum"), gf=("f_goal", "sum"), own=("f_own", "sum"), sh=("f_shot", "mean"), sha=("a_shot", "mean"), fbox=("f_box", "sum"), fs=("f_shot", "sum"), n=("match", "nunique")); G["gkpct"] = 100 * G.gks / G.gk; G["b5pct"] = 100 * G.b5 / G.fe; G["boxpct"] = 100 * G.fbox / G.fs
AL = SA.groupby(["league", "season", "Team"]).mean(numeric_only=True); AR = AL.groupby(level=[0, 1]).rank(ascending=False)
if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    ix = [(("Eredivisie" if t == NC else "2. Bundesliga"), q, t) for t, q in S5]
    print(G.loc[ix].round(1).to_string()); print(G.groupby(level=[0, 1])[["gkpct", "ta", "b5pct"]].rank(ascending=False).loc[ix])
    m = ["Possession", "Field Tilt", "Deep circulation", "Switches", "Crossing", "Tempo", "High Press", "PPDA", "Def line height", "Def action height", "Box entries", "Progressive passes", "Wing play", "Counterpress", "Verticality", "Shots", "GK height", "Long balls", "Low Block"]
    print(AL.loc[ix, m].round(2).T.to_string()); print(AR.loc[ix, m].T.to_string())
    N1 = PA[PA.Team == NC]
    for q in Q:
        g = N1[N1.season == q]; print(q, {k: (int(g["a_goal_" + k].sum()), round(g["a_shot_" + k].mean(), 1), int(g["f_goal_" + k].sum()), round(g["f_shot_" + k].mean(), 1)) for k in ("IN_POSSESSION", "ATTACKING_TRANSITION", "SET_PIECE", "SECOND_BALL", "PENALTY")}, "own ag", g.a_own.sum())
    g = N1[N1.season == "26-27"].sort_values("date"); print(g[["date", "home", "away", "Goals", "Goals against", "Points", "f_shot", "a_shot"]].to_string())
    n2 = SA[SA.Team == NC]; n2 = n2.assign(h=n2.home == NC); print(n2.groupby(["season", "h"])[["Field Tilt", "Possession", "Shots", "Box entries", "PPDA"]].mean().round(1)); print(N1.assign(h=N1.home == NC).groupby(["season", "h"])[["f_shot", "a_shot", "f_goal", "a_goal", "a_shot_ATTACKING_TRANSITION"]].mean().round(2))
    X = XG.reset_index(); X.columns = ["season", "team", "f", "a", "m"]; gl = PA[PA.league == "Eredivisie"].groupby(["season", "Team"]).agg(g=("f_goal", "sum"), o=("f_own", "sum")); print(XG.loc[[(q, NC) for q in Q]]); print(sorted(set(XG.index.get_level_values(1)) ^ set(gl.index.get_level_values(1))))
    T = pd.read_parquet(H / "transitions.parquet"); T["third"] = pd.cut(T.x, [-60, -17.5, 0, 17.5, 60], labels=["own third", "own half mid", "opp half mid", "final third"])
    for t, q in S5: k = SA[(SA.Team == t) & (SA.season == q)].squad_id.iat[0]; g = T[(T.squadId == k) & (T.season == q)]; print(t, q, len(g), g.goal.sum(), (100 * g.third.value_counts(normalize=True)).round(0).to_dict(), g[g.goal].third.value_counts().to_dict(), "L/C/R", (g.y > 11.3).mean().round(2), (g.y.abs() <= 11.3).mean().round(2))
    ls = SA.groupby("season").first(); print("league transitions share", (100 * T[(T.league == "Eredivisie")].third.value_counts(normalize=True)).round(0).to_dict())
    P_ = pd.read_parquet(H / "players.parquet").fillna(0); L = P_[P_.season == "26-27"].groupby(["id", "name"]).sum(numeric_only=True); L["m"] = P_[P_.season == "26-27"].groupby(["id", "name"]).match.nunique(); L["pos"] = L[[c for c in L if c.startswith("pos_")]].idxmax(axis=1).str[4:]; L = L[L["pass"] >= 150]; L["sw100"] = 100 * L.switch / L["pass"]; L["own"] = 100 * L.own3ok / L.own3; L["pp"] = 100 * L.pressok / L.press; print(L[["m", "pos", "pass", "ok", "own3", "own", "switch", "sw100", "press", "pp", "cross"]].sort_values("pass", ascending=False).round(1).to_string(), flush=True)
    os._exit(0)
