import numpy as np, pandas as pd
from metrics import load, parts, METRICS, T5
rng = np.random.default_rng(7)
d = load()
P = parts(d)
for k, (n, den) in P.items():
    d[k + "_n"] = n.astype(float); d[k + "_d"] = den.astype(float)
keys = [m[0] for m in METRICS]

def val(g, k): return g[k + "_n"].sum() / g[k + "_d"].sum()

# ---- league level, bootstrap by match file within league
B = 1000
lg_rows, boots = [], {}
for lg, g in d.groupby("lg"):
    files = g.file.unique(); idx = {f: g.index[g.file == f] for f in files}
    gm = g.groupby("file")[[k + s for k in keys for s in ("_n", "_d")]].sum()
    bs = []
    for _ in range(B):
        s = gm.iloc[rng.integers(0, len(gm), len(gm))].sum()
        bs.append({k: s[k + "_n"] / s[k + "_d"] for k in keys})
    bs = pd.DataFrame(bs); boots[lg] = bs
    for k in keys:
        lg_rows.append(dict(lg=lg, metric=k, value=val(g, k), lo=bs[k].quantile(.05), hi=bs[k].quantile(.95),
                            matches=len(files)))
L = pd.DataFrame(lg_rows)
# T5 pooled = equal-weight mean of the five leagues
t5b = sum(boots[l] for l in T5) / 5
t5v = L[L.lg.isin(T5)].groupby("metric").value.mean()
gap = []
for k, lab, grp, hib in METRICS:
    mls = L[(L.lg == "MLS") & (L.metric == k)].value.iloc[0]
    diff = boots["MLS"][k] - t5b[k]
    p = 2 * min((diff > 0).mean(), (diff < 0).mean()); p = max(p, 1 / B)
    lgv = L[(L.metric == k) & L.lg.isin(T5)].set_index("lg").value
    worse_than = (lgv > mls).sum() if hib else (lgv < mls).sum()
    gap.append(dict(metric=k, label=lab, group=grp, higher_better=hib, mls=mls, t5=t5v[k],
                    pct_diff=100 * (mls / t5v[k] - 1), diff_lo=diff.quantile(.05), diff_hi=diff.quantile(.95), p=p,
                    t5_leagues_better=int(worse_than), t5_floor=(lgv.min() if hib else lgv.max()),
                    t5_floor_league=(lgv.idxmin() if hib else lgv.idxmax())))
G = pd.DataFrame(gap)

# ---- club level (pooled over sampled seasons), T5 club distribution
club = []
for (lg, nm), g in d.groupby(["lg", "name"]):
    r = dict(lg=lg, club=nm, matches=g.file.nunique())
    for k in keys: r[k] = val(g, k)
    club.append(r)
C = pd.DataFrame(club); C = C[C.matches >= 12]
T = C[C.lg.isin(T5)]
for k, lab, grp, hib in METRICS:
    mu, sd = T[k].mean(), T[k].std()
    C["z_" + k] = (C[k] - mu) / sd * (1 if hib else -1)
    G.loc[G.metric == k, "t5_club_p25"] = T[k].quantile(.25 if hib else .75)
    G.loc[G.metric == k, "t5_club_med"] = T[k].median()
    G.loc[G.metric == k, "mls_pctile_in_t5_clubs"] = (100 * ((T[k] < G.loc[G.metric == k, "mls"].iloc[0]).mean()) if hib
                                                       else 100 * ((T[k] > G.loc[G.metric == k, "mls"].iloc[0]).mean()))
    mlsc = C[C.lg == "MLS"][k]
    bar = G.loc[G.metric == k, "t5_club_p25"].iloc[0]
    G.loc[G.metric == k, "mls_clubs_clear_bar"] = int((mlsc >= bar).sum() if hib else (mlsc <= bar).sum())
    G.loc[G.metric == k, "mls_clubs"] = len(mlsc)
for grp in ["Intensity", "Commitment", "Awareness"]:
    C["idx_" + grp] = C[["z_" + m[0] for m in METRICS if m[2] == grp]].mean(axis=1)
C["idx_all"] = C[["idx_Intensity", "idx_Commitment", "idx_Awareness"]].mean(axis=1)

# ---- season trend
S = []
for (lg, sy), g in d.groupby(["lg", "syear"]):
    S.append(dict(lg=lg, syear=sy, **{k: val(g, k) for k in keys}))
S = pd.DataFrame(S)

L.to_csv("league_values.csv", index=False); G.to_csv("mls_vs_t5_gaps.csv", index=False)
C.to_csv("club_values.csv", index=False); S.to_csv("season_trend.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(G.round(3).to_string())
print(L.pivot(index="metric", columns="lg", values="value").round(2))
print(C[C.lg == "MLS"].sort_values("idx_all", ascending=False)[["club", "matches", "idx_Intensity", "idx_Commitment", "idx_Awareness", "idx_all"]].round(2).to_string())
print("T5 club idx_all quartiles", T.shape, C[C.lg.isin(T5)].idx_all.quantile([.1,.25,.5,.75]).round(2).to_dict())
print(S.pivot(index="syear", columns="lg", values="ppda").round(2))
