import sys, warnings
warnings.filterwarnings("ignore")
from wa import *

sh = pd.read_parquet(G + "/shots.parquet"); p = pd.read_parquet(SP + "/passes_tagged.parquet")
mv = pd.read_parquet(SP + "/moves_tagged.parquet"); rt = pd.read_parquet(G + "/ratings.parquet")
s = sh[sh.squad_id == FID].copy(); s["per"] = s.match_id.map(per_)
k = p[(p.squad_id == FID) & p.key_pass].copy(); k["per"] = k.match_id.map(per_)
m = mv[mv.squad_id == FID].copy(); m["per"] = m.match_id.map(per_)
r = rt[rt.squad_id == FID].copy(); r["per"] = r.match_id.map(per_)
N = {"f": 9, "l": 6}
MIN = r.groupby(["player", "per"]).minutes.sum().unstack(fill_value=0)
XG = s.groupby(["player_name", "per"]).m1.sum().unstack(fill_value=0)
XA = k.groupby(["player_name", "per"]).xg.sum().unstack(fill_value=0)
XD = m.groupby(["player_name", "per"]).xd_added.sum().unstack(fill_value=0)
SH = s.groupby(["player_name", "per"]).size().unstack(fill_value=0)
KP = k.groupby(["player_name", "per"]).size().unstack(fill_value=0)
GL = s.groupby(["player_name", "per"]).goal.sum().unstack(fill_value=0)
T = pd.concat({"min": MIN, "xg": XG, "xa": XA, "xd": XD, "sh": SH, "kp": KP, "g": GL}, axis=1).fillna(0)
first = lambda n: n.split()[-1] if n.split()[-1] not in ("Moussa", "Persie", "Elshout", "Juste") else " ".join(n.split()[1:])
LN = lambda n: {"Anis Hadj Moussa": "Hadj Moussa", "Shaqueel van Persie": "Van Persie", "Tobias van den Elshout": "Van den Elshout", "Jeremiah St. Juste": "St. Juste"}.get(n, n.split()[-1])
PCOL = {"Nacho Ferri": C["CORAL"], "Ayase Ueda": C["BLUE"], "Luciano Valente": C["TEAL"], "Gjivai Zechiël": C["GOLD"], "Anis Hadj Moussa": C["PURPLE"],
        "Sem Steijn": "#5E8C9E", "Gaoussou Diarra": "#8FB3C4", "Givairo Read": "#C9A86A"}


def share_tbl(col_s, col_k=None):
    a_ = s[["match_id", "player_name", col_s, "per"]].rename(columns={col_s: "v"})
    if col_k: a_ = pd.concat([a_, k[["match_id", "player_name", col_k, "per"]].rename(columns={col_k: "v"})])
    return a_


def q3_share_stack():
    w, h = 14, 8.4 + DH
    a_ = share_tbl("m1", "xg"); t = a_.groupby(["player_name", "per"]).v.sum().unstack(fill_value=0)
    sh_ = t / t.sum(); top = [n for n in PCOL if n in sh_.index]
    fig, bg = setup(w, h, "Q3 | reliance", "Who produced Feyenoord's xG plus xA",
                    "Share of the team's shot xG plus xA (xG of the shots a player assisted), first 9 matches against the last 6.")
    f1, f2 = sh_["f"], sh_["l"]
    strip(bg, C, w, h, [("Ferri share", f1["Nacho Ferri"], f2["Nacho Ferri"], 0, "{:.0f}%", "pp"),
                        ("Ueda + Diarra share", f1["Ayase Ueda"] + f1["Gaoussou Diarra"], f2.get("Ayase Ueda", 0) + f2.get("Gaoussou Diarra", 0), 0, "{:.0f}%", "pp"),
                        ("Top-3 share", f1.nlargest(3).sum(), f2.nlargest(3).sum(), -1, "{:.0f}%", "pp"),
                        ("Team xG + xA per match", t["f"].sum() / 9, t["l"].sum() / 6, 1, "{:.2f}", "pct")])
    a = pax(fig, w, h, 1.6, 1.4, 11.8, h - 5.3); a.axis("off"); a.set_xlim(0, 1); a.set_ylim(-0.5, 1.5)
    for yi, (per, lab) in enumerate([("l", "LAST 6"), ("f", "FIRST 9")]):
        x0 = 0
        for n in top + ["Others"]:
            v = sh_[per].get(n, 0) if n != "Others" else 1 - sum(sh_[per].get(q, 0) for q in top)
            col = PCOL.get(n, C["MUTED"])
            a.barh(yi, v, 0.62, left=x0, color=col, edgecolor=C["CANVAS"], lw=1.5)
            if v > 0.045: a.text(x0 + v / 2, yi + 0.02, f"{LN(n) if n != 'Others' else 'Others'}\n{v*100:.0f}%", ha="center", va="center", fontsize=9, color="white", **B(9, "white"))
            x0 += v
        a.text(-0.012, yi, lab, ha="right", va="center", fontsize=11, color=C["CORAL"] if per == "l" else C["BLUE"], **B(11, C["CORAL"] if per == "l" else C["BLUE"]))
    bg.text(0.75, 0.95, "Ueda (no minutes) and Diarra (23 minutes) played almost no part in the last 6.", fontsize=9.5, color=C["MUTED2"], va="center")
    save(fig, "q3_share_stack")


def q3_concentration():
    w, h = 13, 8.0
    fig, bg = setup(w, h, "Q3 | concentration", "How concentrated was Feyenoord's attack?",
                    "Share of each team total taken by the single biggest contributor and by the top three. Higher = more reliant on a few.")
    mets = [("Shots", s.assign(v=1), "v"), ("Shot xG", s, "m1"), ("Shot assists", k.assign(v=1), "v"), ("xA", k, "xg"), ("xDanger added", m[m.xd_added > 0], "xd_added")]
    a = pax(fig, w, h, 1.0, 1.3, 11.3, 4.6); clean(a, "y"); x = np.arange(len(mets))
    for j, (per, col, lab) in enumerate([("f", C["BLUE"], "First 9"), ("l", C["CORAL"], "Last 6")]):
        t1, t3 = [], []
        for _, d, c in mets:
            v = d[d.per == per].groupby("player_name")[c].sum(); v = v / v.sum(); t1.append(v.max()); t3.append(v.nlargest(3).sum())
        a.bar(x + (j - 0.5) * 0.36, t3, 0.34, color=col, alpha=0.35)
        a.bar(x + (j - 0.5) * 0.36, t1, 0.34, color=col)
        for xi, v1, v3 in zip(x + (j - 0.5) * 0.36, t1, t3):
            a.text(xi, v1 - 0.035, f"{v1*100:.0f}%", ha="center", fontsize=9.5, color="white", **B(9.5, "white"))
            a.text(xi, v3 + 0.012, f"{v3*100:.0f}%", ha="center", fontsize=9.5, color=col, **B(9.5, col))
    a.set_xticks(x); a.set_xticklabels([q for q, _, _ in mets], fontsize=10.5, color=C["CREAM"]); a.set_ylim(0, 0.85)
    a.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    legend_items(bg, 0.75, 0.85, [("First 9, top player", C["BLUE"], "bar"), ("Last 6, top player", C["CORAL"], "bar")], step=2.6)
    bg.text(6.3, 0.85, "Light bar = top-three share", fontsize=9.5, color=C["MUTED2"], va="center")
    save(fig, "q3_concentration")


def q3_minutes():
    w, h = 14, 10.0
    pv = r.pivot_table(index="player", columns="match_id", values="minutes", aggfunc="sum").reindex(columns=ORDER).fillna(0)
    pv = pv[pv.sum(axis=1) > 150]; pv = pv.loc[pv.sum(axis=1).sort_values(ascending=False).index]
    fig, bg = setup(w, h, "Q3 | selection", "Who played when",
                    "Minutes per Feyenoord league match. Players with more than 150 minutes, sorted by total minutes.")
    a = pax(fig, w, h, 2.6, 1.25, 10.6, 6.0)
    cm = matplotlib.colors.LinearSegmentedColormap.from_list("m", [C["CANVAS"], C["BLUE"]])
    a.imshow(pv.values, aspect="auto", cmap=cm, vmin=0, vmax=95)
    for i in range(pv.shape[0]):
        for j in range(15):
            v = pv.values[i, j]
            if v > 0: a.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8, color="white" if v > 50 else C["CREAM"])
    a.axvline(8.5, color=C["CORAL"], lw=2.5)
    a.set_yticks(range(pv.shape[0])); a.set_yticklabels([LN(n) if n in PCOL or len(n) > 16 else n for n in pv.index], fontsize=9.5, color=C["CREAM"])
    a.set_xticks(range(15)); a.set_xticklabels(match_labels(), fontsize=8, color=C["CREAM"]); a.xaxis.tick_top()
    for sp in a.spines.values(): sp.set_visible(False)
    a.tick_params(length=0)
    a.text(11.5, pv.shape[0] - 0.1, "LAST 6", ha="center", va="top", fontsize=11, color=C["CORAL"], **B(11, C["CORAL"]))
    save(fig, "q3_minutes")


def q3_per90():
    w, h = 14, 9.6 + DH
    t = T[(T["min"]["f"] >= 150) & (T["min"]["l"] >= 150)]
    xg9 = lambda per: (t["xg"][per] + t["xa"][per]) / t["min"][per] * 90
    d = pd.DataFrame({"f": xg9("f"), "l": xg9("l")}).sort_values("f")
    d = d[(d.f + d.l) > 0.12]
    fig, bg = setup(w, h, "Q3 | per 90", "xG plus xA per 90 minutes, player by player",
                    "Players with at least 150 minutes in both periods. Per 90 takes absences out of the picture.")
    pick = ["Nacho Ferri", "Luciano Valente", "Gjivai Zechiël", "Anis Hadj Moussa"]
    strip(bg, C, w, h, [(LN(n), d.loc[n, "f"], d.loc[n, "l"], 1, "{:.2f}", "pct") for n in pick])
    a = pax(fig, w, h, 3.2, 1.55, 9.6, h - 5.75); clean(a, "x"); y = np.arange(len(d))
    for i, (n, rr) in enumerate(d.iterrows()):
        col = C["TEAL"] if rr.l > rr.f else C["CORAL"]
        a.annotate("", xy=(rr.l, i), xytext=(rr.f, i), arrowprops=dict(arrowstyle="-|>", color=col, lw=2, mutation_scale=13))
        a.scatter(rr.f, i, s=70, color=C["BLUE"], zorder=3); a.text(max(rr.f, rr.l) + 0.03, i, f"{rr.f:.2f} → {rr.l:.2f}".replace("→", "to"), va="center", fontsize=9, color=col, **B(9, col))
    a.set_yticks(y); a.set_yticklabels([LN(n) if len(n) > 16 else n for n in d.index], fontsize=10, color=C["CREAM"]); a.set_xlim(0, d.values.max() + 0.35)
    a.set_xlabel("xG + xA per 90", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 1.0, [("First 9", C["BLUE"], "dot"), ("Rose in last 6", C["TEAL"], "line"), ("Fell in last 6", C["CORAL"], "line")], step=2.2)
    save(fig, "q3_per90")


def q3_ferri():
    w, h = 14, 8.6 + DH
    fig, bg = setup(w, h, "Q3 | the main man", "Nacho Ferri's share of Feyenoord's shots and xG",
                    "Per match. Bars = team shot xG, coral part = Ferri. Line = Ferri's share of the team's shots.")
    sx = s.groupby("match_id").m1.sum().reindex(ORDER).fillna(0); fx = s[s.player_name == "Nacho Ferri"].groupby("match_id").m1.sum().reindex(ORDER).fillna(0)
    sn_ = s.groupby("match_id").size().reindex(ORDER).fillna(0); fn = s[s.player_name == "Nacho Ferri"].groupby("match_id").size().reindex(ORDER).fillna(0)
    i1, i2 = list(range(9)), list(range(9, 15))
    strip(bg, C, w, h, [("Ferri share of shots", fn.iloc[i1].sum() / sn_.iloc[i1].sum(), fn.iloc[i2].sum() / sn_.iloc[i2].sum(), 0, "{:.0f}%", "pp"),
                        ("Ferri share of xG", fx.iloc[i1].sum() / sx.iloc[i1].sum(), fx.iloc[i2].sum() / sx.iloc[i2].sum(), 0, "{:.0f}%", "pp"),
                        ("Ferri xG per match", fx.iloc[i1].mean(), fx.iloc[i2].mean(), 1, "{:.2f}", "pct"),
                        ("Rest of team xG per match", (sx - fx).iloc[i1].mean(), (sx - fx).iloc[i2].mean(), 1, "{:.2f}", "pct")])
    a = pax(fig, w, h, 1.1, 1.75, 11.9, 4.6); clean(a, "y"); shade_last6(a); x = np.arange(15)
    a.bar(x, sx - fx, 0.6, color=C["MUTED"], label="Rest of the team"); a.bar(x, fx, 0.6, bottom=sx - fx, color=C["CORAL"], label="Ferri")
    a2 = a.twinx(); a2.plot(x, fn / sn_.replace(0, np.nan), color=C["CREAM"], lw=2, marker="o", ms=5); a2.set_ylim(0, 1.05)
    a2.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1)); a2.tick_params(length=0, colors=C["MUTED2"], labelsize=9)
    for sp in a2.spines.values(): sp.set_visible(False)
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5); a.set_ylabel("Shot xG", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 0.98, [("Rest of the team", C["MUTED"], "bar"), ("Ferri", C["CORAL"], "bar"), ("Ferri share of shots", C["CREAM"], "line")], step=2.4)
    save(fig, "q3_ferri")


def q3_contributors():
    w, h = 14, 8.4 + DH
    a_ = share_tbl("m1", "xg"); pm = a_.groupby(["match_id", "player_name"]).v.sum()
    nc = pm[pm >= 0.15].groupby("match_id").size().reindex(ORDER).fillna(0)
    def eff(mid):
        v = pm.loc[mid]; q = v / v.sum(); return 1 / (q ** 2).sum()
    ef = pd.Series([eff(x_) for x_ in ORDER], index=ORDER)
    fig, bg = setup(w, h, "Q3 | spread", "How many players carried the threat each match",
                    "Bars = players with at least 0.15 xG plus xA in the match. Line = effective number of contributors (inverse Herfindahl of xG plus xA shares).")
    strip(bg, C, w, h, [("Players above 0.15", nc.iloc[:9].mean(), nc.iloc[9:].mean(), 1, "{:.1f}", "pct"), ("Effective contributors", ef.iloc[:9].mean(), ef.iloc[9:].mean(), 1, "{:.1f}", "pct"),
                        ("Distinct shooters per match", s[s.per == "f"].groupby("match_id").player_name.nunique().mean(), s[s.per == "l"].groupby("match_id").player_name.nunique().mean(), 1, "{:.1f}", "pct")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.4); clean(a, "y"); shade_last6(a); x = np.arange(15)
    a.bar(x, nc, 0.6, color=[C["BLUE"]] * 9 + [C["CORAL"]] * 6, alpha=0.8); a.plot(x, ef, color=C["CREAM"], lw=2.2, marker="o", ms=6)
    for xi, v in zip(x, nc): a.text(xi, v + 0.1, f"{v:.0f}", ha="center", fontsize=10, color=C["CREAM"], **B(10, C["CREAM"]))
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5); a.set_ylim(0, max(nc.max(), ef.max()) + 1.2)
    legend_items(bg, 0.75, 0.98, [("Players above 0.15 xG + xA", C["BLUE"], "bar"), ("Effective contributors", C["CREAM"], "line")], step=3.2)
    save(fig, "q3_contributors")


def q3_xdanger_players():
    w, h = 14, 9.6 + DH
    t = T[(T["min"]["f"] + T["min"]["l"]) > 300]
    d = pd.DataFrame({"f": t["xd"]["f"] / 9, "l": t["xd"]["l"] / 6}).sort_values("f").tail(14)
    fig, bg = setup(w, h, "Q3 | ball progression", "xDanger added per match by player",
                    "Net xDanger added by a player's passes, carries and dribbles per Feyenoord match. Who moved the ball into dangerous areas?")
    top = d.sort_values("f").index[-4:][::-1]
    strip(bg, C, w, h, [(LN(n), d.loc[n, "f"], d.loc[n, "l"], 1, "{:.2f}", "abs") for n in top])
    a = pax(fig, w, h, 3.2, 1.2, 9.6, h - 5.4); clean(a, "x"); y = np.arange(len(d))
    a.barh(y + 0.19, d.f, 0.36, color=C["BLUE"], label="First 9"); a.barh(y - 0.19, d.l, 0.36, color=C["CORAL"], label="Last 6")
    for i, (n, rr) in enumerate(d.iterrows()):
        a.text(max(rr.f, 0) + 0.003, i + 0.19, f"{rr.f:.2f}", va="center", fontsize=8.5, color=C["BLUE"])
        a.text(max(rr.l, 0) + 0.003, i - 0.19, f"{rr.l:.2f}", va="center", fontsize=8.5, color=C["CORAL"], **B(8.5, C["CORAL"]))
    a.set_yticks(y); a.set_yticklabels([LN(n) if len(n) > 16 else n for n in d.index], fontsize=10, color=C["CREAM"]); a.axvline(0, color=C["MUTED2"], lw=1)
    a.legend(loc="lower right", frameon=False, fontsize=9.5, labelcolor=C["CREAM"])
    save(fig, "q3_xdanger_players")


def q3_absences():
    w, h = 14, 8.0
    out = ["Ayase Ueda", "Gaoussou Diarra", "Jeremiah St. Juste"]
    fig, bg = setup(w, h, "Q3 | absences", "What the missing players were producing",
                    "Players who featured in the first 9 and played little or no part in the last 6. Per 90 in the first 9.")
    a = pax(fig, w, h, 1.0, 1.35, 11.8, 4.6); a.axis("off"); a.set_xlim(0, 3); a.set_ylim(0, 1)
    rows = [("Minutes, first 9", lambda n: f"{T.loc[n, ('min', 'f')]:.0f}"), ("Minutes, last 6", lambda n: f"{T.loc[n, ('min', 'l')]:.0f}"),
            ("Shots per 90", lambda n: f"{T.loc[n, ('sh', 'f')] / T.loc[n, ('min', 'f')] * 90:.1f}"), ("xG per 90", lambda n: f"{T.loc[n, ('xg', 'f')] / T.loc[n, ('min', 'f')] * 90:.2f}"),
            ("xA per 90", lambda n: f"{T.loc[n, ('xa', 'f')] / T.loc[n, ('min', 'f')] * 90:.2f}"), ("Goals", lambda n: f"{T.loc[n, ('g', 'f')]:.0f}")]
    out = [n for n in out if n in T.index]
    for j, n in enumerate(out):
        cx = j + 0.5; col = PCOL.get(n, C["BLUE"])
        a.add_patch(FancyBboxPatch((j + 0.06, 0.02), 0.88, 0.96, boxstyle="round,pad=0,rounding_size=0.02", fc="#F5F8F9", ec=C["HAIR"], lw=1))
        a.add_patch(Rectangle((j + 0.06, 0.94), 0.88, 0.04, color=col, lw=0))
        a.text(cx, 0.87, n, ha="center", fontsize=13, color=C["CREAM"], **B(13, C["CREAM"]))
        for i, (lab, fn) in enumerate(rows):
            yy = 0.74 - i * 0.12
            a.text(j + 0.14, yy, lab, fontsize=9.5, color=C["MUTED2"], va="center")
            a.text(j + 0.86, yy, fn(n), fontsize=13, ha="right", va="center", color=C["CORAL"] if "last 6" in lab else C["CREAM"], **B(13, C["CORAL"] if "last 6" in lab else C["CREAM"]))
    bg.text(0.75, 1.05, "St. Juste is a centre-back: his column is there for his minutes, not his attacking output. Goalkeeper Ernst also lost his place (818 to 362 minutes).", fontsize=9.5, color=C["MUTED2"], va="center")
    save(fig, "q3_absences")


def vline(a, x0, y0, x1, y1, col, lw):
    a.plot([-y0, -y1], [x0, x1], color=col, lw=lw, alpha=0.8, zorder=3, solid_capstyle="round")


def q3_profile(name, tag):
    w, h = 14, 9.0
    t = T.loc[name]; mn = t["min"]
    p90 = lambda c, per: t[c][per] / mn[per] * 90 if mn[per] > 0 else 0
    fig, bg = setup(w, h, f"Q3 | player profile", f"{name}: first 9 against the last 6",
                    "Left: first 9 matches. Right: last 6. Shots sized by xG (filled = goal). Lines = shot assists, drawn from where the pass was played to where it was received.")
    strip(bg, C, w, h, [("Minutes per match", mn["f"] / 9, mn["l"] / 6, 0, "{:.0f}", "pct"), ("xG per 90", p90("xg", "f"), p90("xg", "l"), 1, "{:.2f}", "pct"),
                        ("xA per 90", p90("xa", "f"), p90("xa", "l"), 1, "{:.2f}", "pct"), ("xDanger added per 90", p90("xd", "f"), p90("xd", "l"), 1, "{:.2f}", "abs")])
    for j, (per, col, lab) in enumerate([("f", C["BLUE"], "FIRST 9"), ("l", C["CORAL"], "LAST 6")]):
        a = pax(fig, w, h, 0.75 + j * 6.4, 1.25, 6.1, h - 5.05); vpitch(a, ymin=12); a.set_adjustable("datalim"); clip = Rectangle((-34, 12), 68, 40.5, transform=a.transData)
        ss = s[(s.player_name == name) & (s.per == per)]; kk = k[(k.player_name == name) & (k.per == per)]
        for _, q in kk.iterrows():
            ex = q.end_x if q.end_x == q.end_x else q.x; ey = q.end_y if q.end_y == q.end_y else q.y
            ln, = a.plot([-q.y, -ey], [q.x, ex], color=C["TEAL"], lw=1.2 + q.xg * 6, alpha=0.8, zorder=3, solid_capstyle="round"); ln.set_clip_path(clip)
        a.scatter(-ss.y, ss.x, s=40 + ss.m1 * 900, facecolor=np.where(ss.goal == 1, col, "none"), edgecolor=col, lw=1.6, zorder=4)
        bg.text(0.75 + j * 6.4 + 3.05, 0.95, f"{lab}  |  {mn[per]:.0f} min  |  {len(ss)} shots, {ss.m1.sum():.2f} xG, {int(ss.goal.sum())} goals  |  {len(kk)} shot assists, {kk.xg.sum():.2f} xA",
               ha="center", fontsize=9, color=col, **B(9, col))
    save(fig, f"q3_profile_{tag}")


if __name__ == "__main__":
    which = sys.argv[1:] or ["q3_share_stack", "q3_concentration", "q3_minutes", "q3_per90", "q3_ferri", "q3_contributors", "q3_xdanger_players", "q3_absences", "profiles"]
    for f in which:
        if f == "profiles":
            for n, tg in [("Nacho Ferri", "ferri"), ("Luciano Valente", "valente"), ("Gjivai Zechiël", "zechiel"), ("Anis Hadj Moussa", "hadj_moussa"), ("Givairo Read", "read"), ("Sem Steijn", "steijn")]:
                q3_profile(n, tg)
        else: globals()[f]()
