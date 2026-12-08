import sys
from wa import *

sh = pd.read_parquet(G + "/shots.parquet")
p1, p2 = fm.iloc[:9], fm.iloc[9:]


def pts_dist(f):
    d = np.array([1.0])
    for _, r in f.iterrows():
        m = np.zeros(4); m[0], m[1], m[3] = r.p_loss, r.p_draw, r.p_win; d = np.convolve(d, m)
    return d


# rolling form
def q1_rolling():
    w, h = 14, 8.6 + DH
    fig, bg = setup(w, h, "Q1 | form line", "Feyenoord's rolling four-match averages",
                    "Attack-level xG for and against, and points per match, averaged over the previous four matches.")
    strip(bg, C, w, h, [("xG for", p1.attack_xg.mean(), p2.attack_xg.mean(), 1, "{:.2f}", "pct"), ("xG against", p1.attack_xg_against.mean(), p2.attack_xg_against.mean(), -1, "{:.2f}", "pct"),
                        ("xG difference", (p1.attack_xg - p1.attack_xg_against).mean(), (p2.attack_xg - p2.attack_xg_against).mean(), 1, "{:+.2f}", "abs"),
                        ("Points per match", p1.pts.mean(), p2.pts.mean(), 1, "{:.2f}", "pct")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.9); clean(a, "y"); x = np.arange(15); shade_last6(a)
    r = lambda s: s.rolling(4, min_periods=1).mean()
    a.plot(x, r(fm.attack_xg), color=C["TEAL"], lw=2.8, marker="o", ms=5, label="xG for")
    a.plot(x, r(fm.attack_xg_against), color=C["CORAL"], lw=2.8, marker="o", ms=5, label="xG against")
    a.plot(x, r(fm.pts.astype(float)), color=C["BLUE"], lw=2, ls="--", label="Points per match")
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_ylim(0, 3.2); a.set_xlim(-0.5, 14.5)
    a.text(11.5, 3.0, "LAST 6", ha="center", fontsize=11, color=C["CORAL"], **B(11, C["CORAL"]))
    a.legend(loc="upper left", frameon=False, fontsize=9.5, labelcolor=C["CREAM"], ncol=3)
    save(fig, "q1_rolling")


def q1_goals_vs_xg():
    w, h = 14, 9.2 + DH
    gs = sh[sh.squad_id == FID].groupby("match_id").agg(g=("goal", "sum"), xg=("m1", "sum"))
    ga = sh[sh.squad_against == FID].groupby("match_id").agg(g=("goal", "sum"), xg=("m1", "sum"))
    f = fm.set_index("match_id"); f = f.join(gs.add_prefix("f_")).join(ga.add_prefix("a_")).fillna(0).reset_index()
    q = lambda d: (d.f_g - d.f_xg).mean(); fa, la = f.iloc[:9], f.iloc[9:]
    fig, bg = setup(w, h, "Q1 | finishing by match", "Goals against shot xG, match by match",
                    "Top: Feyenoord's goals (bar) and shot xG (dot). Bottom: goals conceded and shot xG against. Own goals not included.")
    strip(bg, C, w, h, [("Goals minus xG, for", q(fa), q(la), 1, "{:+.2f}", "abs"), ("Goals minus xG, against", (fa.a_g - fa.a_xg).mean(), (la.a_g - la.a_xg).mean(), -1, "{:+.2f}", "abs"),
                        ("Goals scored per match", fa.f_g.mean(), la.f_g.mean(), 1, "{:.2f}", "pct")])
    x = np.arange(15)
    for k, (pre, col, lab, b0) in enumerate([("f_", C["TEAL"], "SCORED", 4.5), ("a_", C["CORAL"], "CONCEDED", 1.65)]):
        a = pax(fig, w, h, 1.1, b0, 12.2, 2.4); clean(a, "y"); shade_last6(a)
        a.bar(x, f[pre + "g"], 0.55, color=col, alpha=.85, zorder=2)
        a.scatter(x, f[pre + "xg"], s=70, color=C["CANVAS"], edgecolor=C["CREAM"], lw=1.8, zorder=3)
        for i, r in f.iterrows():
            d = r[pre + "g"] - r[pre + "xg"]; c_ = C["TEAL"] if (d > 0) == (pre == "f_") else C["CORAL"]
            a.text(i, max(r[pre + "g"], r[pre + "xg"]) + 0.35, f"{d:+.1f}".replace("-", "−"), ha="center", fontsize=8.5, color=c_, **B(8.5, c_))
        a.set_ylim(0, 8.2); a.set_xlim(-0.5, 14.5); a.set_xticks(x)
        a.set_xticklabels(match_labels() if k == 1 else [""] * 15, fontsize=8.5, color=C["CREAM"])
        lbl(a, -0.4, 7.4, lab, 10, col)
    legend_items(bg, 0.75, 0.98, [("Goals", C["MUTED2"], "bar"), ("Shot xG", C["CREAM"], "ring")])
    save(fig, "q1_goals_vs_xg")


def q1_finishing_league():
    w, h = 13, 9.6 + DH
    d = TT.assign(fin=(TT.goals_shots - TT.xg) / TT.mp, gk=(TT.goals_faced_shots - TT.psxg_faced) / TT.mp).sort_values("fin")
    s1, s2 = sh[(sh.squad_id == FID) & sh.match_id.isin(FIRST)], sh[(sh.squad_id == FID) & sh.match_id.isin(LAST)]
    fig, bg = setup(w, h, "Q1 | finishing", "Finishing: goals from shots minus shot xG per match",
                    "Positive = scoring more than the chances suggest. Feyenoord's finishing is close to average over the season.")
    strip(bg, C, w, h, [("Goals minus xG", (s1.goal.sum() - s1.m1.sum()) / 9, (s2.goal.sum() - s2.m1.sum()) / 6, 1, "{:+.2f}", "abs"),
                        ("Conversion", s1.goal.mean(), s2.goal.mean(), 1, "{:.0f}%", "pp"),
                        ("Shots on target", s1.on_target.mean(), s2.on_target.mean(), 1, "{:.0f}%", "pp")])
    a = pax(fig, w, h, 2.4, 1.2, 9.6, h - 5.4); clean(a)
    y = np.arange(len(d))
    for i, (t, r) in enumerate(d.iterrows()):
        hl = t == F; col = C["CORAL"] if hl else (C["TEAL"] if r.fin > 0 else C["MUTED"])
        a.barh(i, r.fin, color=col, height=.62)
        a.text(r.fin + (0.02 if r.fin >= 0 else -0.02), i, f"{r.fin:+.2f}".replace("-", "−"), va="center", ha="left" if r.fin >= 0 else "right", fontsize=9, color=C["CORAL"] if hl else C["MUTED2"], **(B(9, C["CORAL"]) if hl else {}))
    a.axvline(0, color=C["MUTED2"], lw=1); a.set_yticks(y); a.set_yticklabels([sn(t) for t in d.index], fontsize=10)
    for lab in a.get_yticklabels():
        hl = lab.get_text() == "Feyenoord"; lab.set_color(C["CORAL"] if hl else C["CREAM"])
        if hl: lab.set_path_effects(S.bold(10, C["CORAL"]))
    a.set_xlim(-0.75, 0.75); a.set_xlabel("Goals from shots minus shot xG, per match", color=C["MUTED2"], fontsize=10)
    save(fig, "q1_finishing_league")


def q1_points_dist():
    w, h = 14, 7.8 + DH
    d1, d2 = pts_dist(p1), pts_dist(p2)
    pr = d2[:4].sum()
    fig, bg = setup(w, h, "Q1 | how unlikely", "How likely were these results, given the chances?",
                    f"Exact points distribution from each match's win, draw and loss probabilities (xPts). Three points or fewer from the last 6 had a {pr*100:.0f}% chance.")
    strip(bg, C, w, h, [("xPts per match", p1.xpts.mean(), p2.xpts.mean(), 1, "{:.2f}", "pct"), ("Points per match", p1.pts.mean(), p2.pts.mean(), 1, "{:.2f}", "pct"),
                        ("Chance of doing this badly or worse", d1[:int(p1.pts.sum()) + 1].sum(), pr, 0, "{:.0f}%", "pp")])
    for j, (lab, d, act, n) in enumerate([("FIRST 9 MATCHES", d1, int(p1.pts.sum()), 9), ("LAST 6 MATCHES", d2, int(p2.pts.sum()), 6)]):
        a = pax(fig, w, h, 0.9 + j * 6.7, 1.6, 5.9, 4.1); clean(a, "y")
        x = np.arange(len(d))
        a.bar(x, d * 100, 0.8, color=[C["CORAL"] if v == act else (C["BLUE"] if (v <= act) else C["MUTED"]) for v in x], alpha=.9)
        a.set_xlim(-0.8, 3 * n + 0.8); a.set_xlabel("Points", color=C["MUTED2"], fontsize=10); a.set_ylabel("Probability %", color=C["MUTED2"], fontsize=10)
        a.annotate(f"Actual: {act}", xy=(act, d[act] * 100), xytext=(act + (3 if j else -6), d.max() * 100 * 0.95), fontsize=10.5, color=C["CORAL"],
                   arrowprops=dict(arrowstyle="-", color=C["CORAL"], lw=1), **B(10.5, C["CORAL"]))
        lbl(a, -0.6, d.max() * 112, lab)
        a.set_ylim(0, d.max() * 118)
    legend_items(bg, 0.75, 0.98, [("Actual total", C["CORAL"], "bar"), ("At or below actual", C["BLUE"], "bar"), ("Above actual", C["MUTED"], "bar")], step=2.4)
    save(fig, "q1_points_distribution")


def q1_xpts_vs_league():
    w, h = 13, 9.6 + DH
    L6 = []
    for t, g in TM.sort_values("date").groupby("team"):
        g6 = g.tail(6); L6.append(dict(team=t, pts=g6.pts.sum(), xpts=g6.xpts.sum()))
    d = pd.DataFrame(L6).set_index("team").sort_values("xpts")
    rk = d.xpts.rank(ascending=False)[F]; rp = d.pts.rank(ascending=False, method="min")[F]
    fig, bg = setup(w, h, "Q1 | form table", "The last six matches for every team: points and expected points",
                    f"Each team's own last 6 league matches. Feyenoord rank {rk:.0f}th on xPts but {rp:.0f}th on points in this window.")
    a = pax(fig, w, h, 2.4, 1.2, 9.8, h - 3.6); clean(a)
    for i, (t, r) in enumerate(d.iterrows()):
        hl = t == F; col = C["CORAL"] if hl else C["BLUE"]
        a.plot([r.xpts, r.pts], [i, i], color=col if hl else C["MUTED"], lw=2.4 if hl else 1.3, alpha=1 if hl else .6)
        a.scatter(r.xpts, i, s=90, facecolor=C["CANVAS"], edgecolor=col, lw=2, zorder=3); a.scatter(r.pts, i, s=90, color=col, zorder=4)
        dd = r.pts - r.xpts; a.text(max(r.pts, r.xpts) + 0.5, i, f"{dd:+.1f}".replace("-", "−"), va="center", fontsize=9.5, color=C["CORAL"] if hl else C["MUTED2"], **(B(9.5, C["CORAL"]) if hl else {}))
    a.set_yticks(range(len(d))); a.set_yticklabels([sn(t) for t in d.index], fontsize=10)
    for lab in a.get_yticklabels():
        hl = lab.get_text() == "Feyenoord"; lab.set_color(C["CORAL"] if hl else C["CREAM"])
        if hl: lab.set_path_effects(S.bold(10, C["CORAL"]))
    a.set_xlim(0, 18.5); a.set_xlabel("Points from the last 6 matches", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 0.98, [("Points", C["BLUE"], "dot"), ("xPts", C["BLUE"], "ring")])
    save(fig, "q1_form_table")


def q1_league_scatter():
    w, h = 12, 10.4
    d = TM.groupby("team").agg(xf=("attack_xg", "mean"), xa=("attack_xg_against", "mean"))
    fig, bg = setup(w, h, "Q1 | baseline", "Feyenoord's two halves against the whole league",
                    "Attack-level xG for and against per match. Grey: every team's season. Feyenoord split into the first 9 and the last 6.")
    a = pax(fig, w, h, 1.2, 1.25, 9.8, 6.9); clean(a, "both")
    for t, r in d.iterrows():
        if t == F: continue
        a.scatter(r.xf, r.xa, s=80, color=C["MUTED"], alpha=.8); a.text(r.xf + 0.03, r.xa + 0.03, sn(t), fontsize=8.5, color=C["MUTED2"])
    pts_ = [("Feyenoord first 9", p1.attack_xg.mean(), p1.attack_xg_against.mean(), C["BLUE"]), ("Feyenoord season", d.loc[F, "xf"], d.loc[F, "xa"], C["GOLD"]), ("Feyenoord last 6", p2.attack_xg.mean(), p2.attack_xg_against.mean(), C["CORAL"])]
    for lab, x_, y_, col in pts_:
        a.scatter(x_, y_, s=240, color=col, zorder=4, edgecolor=C["CANVAS"], lw=1.5)
        a.text(x_ - 0.06, y_ - 0.06, lab, fontsize=11, color=col, zorder=5, ha="right", **B(11, col))
    a.annotate("", xy=(pts_[2][1], pts_[2][2]), xytext=(pts_[0][1], pts_[0][2]), arrowprops=dict(arrowstyle="-|>", color=C["CORAL"], lw=2, mutation_scale=16, shrinkA=10, shrinkB=10), zorder=3)
    a.invert_yaxis()
    a.set_xlabel("xG for per match", color=C["MUTED2"], fontsize=10); a.set_ylabel("xG against per match (better = higher)", color=C["MUTED2"], fontsize=10)
    a.set_xlim(0.95, 2.8)
    save(fig, "q1_league_scatter")


def q1_shot_quality():
    w, h = 14, 7.6 + DH
    s = sh[sh.squad_id == FID]; s1, s2 = s[s.match_id.isin(FIRST)], s[s.match_id.isin(LAST)]
    hi = lambda x, n: (x.m1 >= 0.3).sum() / n
    fig, bg = setup(w, h, "Q1 | chance quality", "How good are Feyenoord's chances?",
                    "Feyenoord shots per match by xG band, first 9 against the last 6. The top band is shots worth 0.30 xG or more.")
    strip(bg, C, w, h, [("Shots per match", len(s1) / 9, len(s2) / 6, 1, "{:.1f}", "pct"), ("xG per shot", s1.m1.mean(), s2.m1.mean(), 1, "{:.2f}", "pct"),
                        ("Shots of 0.30+ xG", hi(s1, 9), hi(s2, 6), 1, "{:.2f}", "pct"), ("Shots under 0.05 xG", (s1.m1 < .05).mean(), (s2.m1 < .05).mean(), -1, "{:.0f}%", "pp")])
    bins = [0, .05, .1, .2, .3, 1.01]; labs = ["< 0.05", "0.05-0.10", "0.10-0.20", "0.20-0.30", "0.30+"]
    c1 = pd.cut(s1.m1, bins, right=False).value_counts(sort=False).values / 9; c2 = pd.cut(s2.m1, bins, right=False).value_counts(sort=False).values / 6
    a = pax(fig, w, h, 1.2, 1.3, 12.1, 4.1); clean(a, "y"); x = np.arange(5)
    a.axvspan(3.5, 4.5, color=C["TRACK"], lw=0, zorder=0)
    a.bar(x - 0.2, c1, 0.38, color=C["BLUE"]); a.bar(x + 0.2, c2, 0.38, color=C["CORAL"])
    for i in range(5):
        a.text(i - 0.2, c1[i] + 0.15, f"{c1[i]:.1f}", ha="center", fontsize=10, color=C["BLUE"])
        a.text(i + 0.2, c2[i] + 0.15, f"{c2[i]:.1f}", ha="center", fontsize=11, color=C["CORAL"], **B(11, C["CORAL"]))
    a.set_xticks(x); a.set_xticklabels([l + " xG" for l in labs], fontsize=10, color=C["CREAM"]); a.set_ylabel("Shots per match", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 0.98, [("First 9", C["BLUE"], "bar"), ("Last 6", C["CORAL"], "bar")])
    save(fig, "q1_shot_quality")


def q1_big_chances():
    w, h = 14, 8.4 + DH
    S_for, S_ag = sh[sh.squad_id == FID], sh[sh.squad_against == FID]
    g = lambda d: d.groupby("match_id").m1
    f = fm.assign(xf=fm.match_id.map(g(S_for).sum()).fillna(0), xa=fm.match_id.map(g(S_ag).sum()).fillna(0),
                  nf=fm.match_id.map(g(S_for).size()).fillna(0), na=fm.match_id.map(g(S_ag).size()).fillna(0))
    per = lambda d, M: d[d.match_id.isin(M)]
    fig, bg = setup(w, h, "Q1 | chances for and against", "Shot xG for and against, match by match",
                    "Bars = shot xG. Number above the bar = shots. The average chance Feyenoord conceded got much better in the last 6.")
    strip(bg, C, w, h, [("xG per shot, for", per(S_for, FIRST).m1.mean(), per(S_for, LAST).m1.mean(), 1, "{:.2f}", "pct"),
                        ("xG per shot, against", per(S_ag, FIRST).m1.mean(), per(S_ag, LAST).m1.mean(), -1, "{:.2f}", "pct"),
                        ("Shots of 0.30+ xG, against", (per(S_ag, FIRST).m1 >= .3).sum() / 9, (per(S_ag, LAST).m1 >= .3).sum() / 6, -1, "{:.2f}", "pct"),
                        ("Shot xG difference", (f.xf - f.xa)[:9].mean(), (f.xf - f.xa)[9:].mean(), 1, "{:+.2f}", "abs")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.4); clean(a, "y"); shade_last6(a); x = np.arange(15)
    a.bar(x - .19, f.xf, .36, color=C["TEAL"]); a.bar(x + .19, f.xa, .36, color=C["CORAL"])
    for xi, v, n in zip(x - .19, f.xf, f.nf): a.text(xi, v + 0.05, f"{n:.0f}", ha="center", fontsize=8.5, color=C["TEAL"], **B(8.5, C["TEAL"]))
    for xi, v, n in zip(x + .19, f.xa, f.na): a.text(xi, v + 0.05, f"{n:.0f}", ha="center", fontsize=8.5, color=C["CORAL"], **B(8.5, C["CORAL"]))
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5); a.set_ylabel("Shot xG", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 0.98, [("Shot xG for", C["TEAL"], "bar"), ("Shot xG against", C["CORAL"], "bar")], step=2.4)
    save(fig, "q1_chance_quality_matches")


def q1_home_away():
    w, h = 13, 7.8
    fig, bg = setup(w, h, "Q1 | home and away", "Home and away, first 9 against the last 6",
                    "Per match. Small samples: each bar is 3 to 5 matches.")
    groups = [("Home, first 9", p1[p1.home]), ("Home, last 6", p2[p2.home]), ("Away, first 9", p1[~p1.home]), ("Away, last 6", p2[~p2.home])]
    mets = [("Points", "pts"), ("xPts", "xpts"), ("xG for", "attack_xg"), ("xG against", "attack_xg_against")]
    a = pax(fig, w, h, 1.0, 1.25, 11.3, 4.4); clean(a, "y"); x = np.arange(len(mets))
    cols = [C["BLUE"], C["CORAL"], "#8FB3C6", "#F2B08F"]
    for k, (lab, g) in enumerate(groups):
        v = [g[m].mean() for _, m in mets]; xx = x - 0.3 + k * 0.2
        a.bar(xx, v, 0.19, color=cols[k], label=f"{lab} ({len(g)})")
        for xi, vi in zip(xx, v): a.text(xi, vi + 0.05, f"{vi:.1f}", ha="center", fontsize=8.5, color=C["MUTED2"])
    a.set_xticks(x); a.set_xticklabels([m[0] for m in mets], fontsize=10.5, color=C["CREAM"])
    a.legend(loc="upper right", frameon=False, fontsize=9.5, labelcolor=C["CREAM"], ncol=2)
    save(fig, "q1_home_away")


for fn in (q1_rolling, q1_goals_vs_xg, q1_finishing_league, q1_points_dist, q1_xpts_vs_league, q1_league_scatter, q1_shot_quality, q1_big_chances, q1_home_away):
    if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]: fn()
