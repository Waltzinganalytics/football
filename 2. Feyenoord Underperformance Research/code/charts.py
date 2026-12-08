import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc, Circle
from xdanger.reports import style as S
from delta import strip, DH
S.use("fog", source="Data: IMPECT", author="Marc Lamberts")
C = S.colors()
OUT = "build"
G = "lake/gold/impect/Eredivisie 2026-2027"
SRC = "Data: IMPECT | Eredivisie 2026-2027, 134 matches to 6 Dec | xDanger 3.1 attack-level xG, xDanger, xPts"
F, FID = "Feyenoord Rotterdam", 405
t = pd.read_csv("out/team_table.csv").set_index("team")
m = pd.read_csv("out/team_matches.csv")
sh = pd.read_parquet(f"{G}/shots.parquet")
SHORT = {"Go Ahead Eagles Deventer": "Go Ahead Eagles", "SC Cambuur Leeuwarden": "Cambuur", "FC Twente Enschede": "Twente",
         "Feyenoord Rotterdam": "Feyenoord", "Excelsior Rotterdam": "Excelsior", "Sparta Rotterdam": "Sparta",
         "PSV Eindhoven": "PSV", "Ajax Amsterdam": "Ajax", "AZ Alkmaar": "AZ", "SC Heerenveen": "Heerenveen",
         "Fortuna Sittard": "Fortuna Sittard", "FC Groningen": "Groningen", "NEC Nijmegen": "NEC", "PEC Zwolle": "PEC Zwolle",
         "FC Utrecht": "Utrecht", "SC Telstar": "Telstar", "ADO Den Haag": "ADO Den Haag", "Willem II Tilburg": "Willem II"}
sn = lambda x: SHORT.get(x, x)
B = lambda s, c: dict(path_effects=S.bold(s, c))

def save(fig, name):
    p = f"{OUT}/{name}.png"; fig.savefig(p, dpi=200, facecolor=C["CANVAS"]); plt.close(fig); print(p)

def grid(a, axis="x"):
    a.grid(axis=axis, color=C["HAIR"], lw=0.8); a.set_axisbelow(True)

# 1 Points vs xPts
def c1():
    w, h = 12, 9.5
    S.SOURCE = SRC
    fig, bg = S.setup(w, h, "Eredivisie 2026-2027 | expected points", "Feyenoord: 2nd on xPts, 6th on points",
                      "Points (dot) against xPts from both teams' attack-level xG (ring). Sorted by xPts. Feyenoord are 5.6 points short.")
    a = S.plot_axes(fig, w, h, 2.6, 1.25, 1.3, 2.35)
    d = t.sort_values("xpts")
    y = np.arange(len(d))
    for i, (team, r) in enumerate(d.iterrows()):
        hl = team == F
        col = C["CORAL"] if hl else C["BLUE"]
        a.plot([r.xpts, r.pts], [i, i], color=col if hl else C["MUTED"], lw=2.4 if hl else 1.4, alpha=1 if hl else .6, zorder=2)
        a.scatter(r.xpts, i, s=95, facecolor=C["CANVAS"], edgecolor=col, lw=2, zorder=3)
        a.scatter(r.pts, i, s=95, color=col, zorder=4)
        diff = r.pts - r.xpts
        a.text(max(r.pts, r.xpts) + 0.9, i, f"{diff:+.1f}", va="center", fontsize=9.5,
               color=C["CORAL"] if hl else (C["TEAL"] if diff > 0 else C["MUTED2"]), **(B(9.5, C["CORAL"]) if hl else {}))
    a.set_yticks(y); a.set_yticklabels([f"{sn(x)}  ({int(t.loc[x,'pos'])})" for x in d.index], fontsize=10.5)
    for lab in a.get_yticklabels():
        if lab.get_text().startswith("Feyenoord"): lab.set_color(C["CORAL"]); lab.set_path_effects(S.bold(10.5, C["CORAL"]))
        else: lab.set_color(C["CREAM"])
    a.set_xlim(0, 40); grid(a); a.set_xlabel("Points", color=C["MUTED2"], fontsize=10)
    a.scatter([], [], color=C["BLUE"], s=70, label="Points"); a.scatter([], [], facecolor=C["CANVAS"], edgecolor=C["BLUE"], lw=2, s=70, label="xPts")
    a.legend(loc="lower right", frameon=False, fontsize=10, labelcolor=C["CREAM"])
    a.text(-0.01, 1.02, "Team  (league position)", transform=a.transAxes, ha="right", fontsize=9, color=C["MUTED"])
    save(fig, "01_points_vs_xpts")

# 2 xDanger for vs against
def c2():
    w, h = 12, 9.5
    S.SOURCE = SRC
    fig, bg = S.setup(w, h, "Eredivisie 2026-2027 | xDanger per match", "Feyenoord: second-best xDanger balance in the league",
                      "Attack xDanger (shot plus rebounds and second balls, counted once per attack) created and allowed per match.")
    a = S.plot_axes(fig, w, h, 1.4, 1.35, 1.0, 2.3)
    x = t.axd / t.mp; yv = t.axda / t.mp
    OFF = {"Go Ahead Eagles Deventer": (-12, -16), "SC Cambuur Leeuwarden": (9, 2), "ADO Den Haag": (9, 3), "PEC Zwolle": (9, -12),
           "Fortuna Sittard": (-45, 12), "NEC Nijmegen": (9, -2), "Sparta Rotterdam": (9, -12), "FC Twente Enschede": (-50, -16)}
    a.axvline(x.mean(), color=C["HAIR"], lw=1.2); a.axhline(yv.mean(), color=C["HAIR"], lw=1.2)
    for team in t.index:
        hl = team == F
        a.scatter(x[team], yv[team], s=260 if hl else 120, color=C["CORAL"] if hl else C["BLUE"], alpha=1 if hl else .75,
                  edgecolor=C["CANVAS"], lw=1.5, zorder=3)
        a.annotate(sn(team), (x[team], yv[team]), xytext=OFF.get(team, (9, -3 if hl else 4)), textcoords="offset points", fontsize=11 if hl else 9,
                   color=C["CORAL"] if hl else C["CREAM"], **(B(11, C["CORAL"]) if hl else {}))
    a.invert_yaxis(); grid(a, "both")
    a.set_xlabel("xDanger created per match", color=C["MUTED2"], fontsize=10); a.set_ylabel("xDanger allowed per match (better is up)", color=C["MUTED2"], fontsize=10)
    a.text(0.72, 0.98, "top right: create more, allow less", transform=a.transAxes, ha="right", va="top", fontsize=9.5, color=C["TEAL"], **B(9.5, C["TEAL"]))
    a.text(0.16, 0.06, "create less, allow more", transform=a.transAxes, ha="left", va="bottom", fontsize=9.5, color=C["MUTED"])
    save(fig, "02_xdanger_for_against")

# 3 Season timeline
def c3():
    w, h = 14, 10 + DH
    S.SOURCE = SRC
    f = m[m.team == F].sort_values("date").reset_index(drop=True)
    fig, bg = S.setup(w, h, "Feyenoord | match by match", "Results and chances by match: the drop since PSV away",
                      "Top: attack xDanger for and against per match, with the score. Bottom: cumulative points against cumulative xPts.")
    p1, p2 = f.iloc[:9], f.iloc[9:]
    strip(bg, C, w, h, [("Points per match", p1.pts.mean(), p2.pts.mean(), 1, "{:.2f}", "pct"), ("xPts per match", p1.xpts.mean(), p2.xpts.mean(), 1, "{:.2f}", "pct"), ("xDanger for", p1.attack_xdanger.mean(), p2.attack_xdanger.mean(), 1, "{:.2f}", "pct"), ("xDanger against", p1.attack_xdanger_against.mean(), p2.attack_xdanger_against.mean(), -1, "{:.2f}", "pct")])
    a = fig.add_axes([1.2 / w, 4.35 / h, 1 - 2.0 / w, 3.25 / h]); b = fig.add_axes([1.2 / w, 1.25 / h, 1 - 2.0 / w, 2.55 / h])
    for ax in (a, b):
        ax.set_facecolor(C["CANVAS"]); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(colors=C["MUTED2"], labelsize=9, length=0)
    x = np.arange(len(f))
    for ax in (a, b): ax.axvspan(8.5, len(f) - 0.5, color=C["TRACK"], lw=0, zorder=0)
    a.bar(x - 0.19, f.attack_xdanger, 0.36, color=C["TEAL"], label="xDanger for", zorder=2)
    a.bar(x + 0.19, f.attack_xdanger_against, 0.36, color=C["CORAL"], label="xDanger against", zorder=2)
    for i, r in f.iterrows():
        col = {3: C["TEAL"], 1: C["GOLD"], 0: C["CORAL"]}[r.pts]
        a.text(i, 4.35, f"{r.gf}-{r.ga}", ha="center", fontsize=10, color=col, **B(10, col))
    a.set_ylim(0, 4.7); grid(a, "y"); a.set_xticks([]); a.set_ylabel("xDanger", color=C["MUTED2"], fontsize=10)
    a.legend(loc="upper left", bbox_to_anchor=(0, 0.9), frameon=False, fontsize=9.5, labelcolor=C["CREAM"])
    a.text(11.5, 3.75, "Last 6: 0.5 pts per match from 1.52 xPts", ha="center", fontsize=10, color=C["CREAM"], **B(10, C["CREAM"]))
    b.plot(x, f.pts.cumsum(), color=C["CORAL"], lw=2.6, marker="o", ms=5, label="Points")
    b.plot(x, f.xpts.cumsum(), color=C["BLUE"], lw=2.2, ls="--", label="xPts")
    b.fill_between(x, f.pts.cumsum(), f.xpts.cumsum(), where=f.pts.cumsum() < f.xpts.cumsum(), color=C["CORAL"], alpha=.15, lw=0)
    b.text(x[-1] + 0.15, f.pts.sum(), f"{f.pts.sum():.0f}", va="center", color=C["CORAL"], fontsize=10, **B(10, C["CORAL"]))
    b.text(x[-1] + 0.15, f.xpts.sum(), f"{f.xpts.sum():.1f}", va="center", color=C["BLUE"], fontsize=10)
    grid(b, "y"); b.set_xticks(x); b.set_xlim(-0.6, len(f) - 0.2); a.set_xlim(-0.6, len(f) - 0.2)
    TL = {"Go Ahead Eagles": "GA Eagles", "Fortuna Sittard": "Fortuna", "ADO Den Haag": "ADO", "Heerenveen": "Heerenveen", "Excelsior": "Excelsior", "PEC Zwolle": "PEC"}
    b.set_xticklabels([f"{TL.get(sn(r.opp), sn(r.opp))}\n{'H' if r.home else 'A'}  {r.date[8:10]}-{r.date[5:7]}" for _, r in f.iterrows()], fontsize=8.5, rotation=0, color=C["CREAM"])
    b.legend(loc="upper left", frameon=False, fontsize=9.5, labelcolor=C["CREAM"]); b.set_ylabel("Cumulative", color=C["MUTED2"], fontsize=10)
    save(fig, "03_feyenoord_timeline")

# 4 Two halves
def c4():
    w, h = 14, 8.5 + DH
    S.SOURCE = SRC
    f = m[m.team == F].sort_values("date").reset_index(drop=True)
    p1, p2 = f.iloc[:9], f.iloc[9:]
    sh_f = sh[sh.squad_id == FID]
    n1 = sh_f.match_id.isin(p1.match_id).sum() / 9; n2 = sh_f.match_id.isin(p2.match_id).sum() / 6
    rows = [("Points", p1.pts.mean(), p2.pts.mean(), True), ("xPts", p1.xpts.mean(), p2.xpts.mean(), True),
            ("Goals for", p1.gf.mean(), p2.gf.mean(), True), ("Goals against", p1.ga.mean(), p2.ga.mean(), False),
            ("Attack xG for", p1.attack_xg.mean(), p2.attack_xg.mean(), True), ("Attack xG against", p1.attack_xg_against.mean(), p2.attack_xg_against.mean(), False),
            ("xDanger for", p1.attack_xdanger.mean(), p2.attack_xdanger.mean(), True), ("xDanger against", p1.attack_xdanger_against.mean(), p2.attack_xdanger_against.mean(), False)]
    fig, bg = S.setup(w, h, "Feyenoord | two halves of the season", "First 9 matches against the last 6, per match",
                      f"First 9 matches run to 17 Oct; the last 6 start with PSV away. Shots per match fell from {n1:.1f} to {n2:.1f}.")
    strip(bg, C, w, h, [("Points per match", p1.pts.mean(), p2.pts.mean(), 1, "{:.2f}", "pct"), ("xPts per match", p1.xpts.mean(), p2.xpts.mean(), 1, "{:.2f}", "pct"), ("Attack xG for", p1.attack_xg.mean(), p2.attack_xg.mean(), 1, "{:.2f}", "pct"), ("Attack xG against", p1.attack_xg_against.mean(), p2.attack_xg_against.mean(), -1, "{:.2f}", "pct")])
    a = S.plot_axes(fig, w, h, 2.6, 1.2, 1.4, 2.3 + DH)
    y = np.arange(len(rows))[::-1]
    for yi, (lab, v1, v2, up) in zip(y, rows):
        worse = (v2 < v1) if up else (v2 > v1)
        col = C["CORAL"] if worse else C["TEAL"]
        a.plot([v1, v2], [yi, yi], color=col, lw=2.2, zorder=2)
        a.scatter(v1, yi, s=110, facecolor=C["CANVAS"], edgecolor=C["MUTED2"], lw=2, zorder=3)
        a.scatter(v2, yi, s=110, color=col, zorder=4)
        a.text(v1, yi + 0.3, f"{v1:.2f}" if v1 < 10 else f"{v1:.1f}", ha="center", fontsize=8.5, color=C["MUTED2"])
        a.text(v2, yi + 0.3, f"{v2:.2f}" if v2 < 10 else f"{v2:.1f}", ha="center", fontsize=8.5, color=col, **B(8.5, col))
    a.set_yticks(y); a.set_yticklabels([r[0] for r in rows], fontsize=10.5, color=C["CREAM"])
    a.set_xlim(0, 3.8); grid(a); a.set_ylim(-0.6, len(rows) - 0.3)
    a.scatter([], [], facecolor=C["CANVAS"], edgecolor=C["MUTED2"], lw=2, s=70, label="First 9 matches")
    a.scatter([], [], color=C["CORAL"], s=70, label="Last 6 (coral = worse)")
    a.legend(loc="lower right", frameon=False, fontsize=10, labelcolor=C["CREAM"])
    save(fig, "04_feyenoord_two_halves")

# 5 Goals conceded vs PSxG faced
def c5():
    w, h = 12, 9.5
    S.SOURCE = SRC + " | PSxG = post-shot xG of shots on target"
    d = t.assign(gap=t.goals_faced_shots - t.psxg_faced).sort_values("gap")
    fig, bg = S.setup(w, h, "Eredivisie 2026-2027 | shot stopping", "Goals conceded against PSxG faced, by team",
                      "Goals conceded from shots minus PSxG faced. Positive = more goals than expected. Tjark Ernst: 20 conceded from 15.6 PSxG.")
    a = S.plot_axes(fig, w, h, 2.4, 1.25, 1.3, 2.35)
    y = np.arange(len(d))
    for i, (team, r) in enumerate(d.iterrows()):
        hl = team == F
        col = C["CORAL"] if hl else (C["MUTED"] if r.gap > 0 else C["TEAL"])
        a.barh(i, r.gap, color=col, height=0.62, alpha=1 if hl else .8)
        a.text(r.gap + (0.25 if r.gap >= 0 else -0.25), i, f"{r.gap:+.1f}", va="center", ha="left" if r.gap >= 0 else "right",
               fontsize=9.5, color=C["CORAL"] if hl else C["MUTED2"], **(B(9.5, C["CORAL"]) if hl else {}))
    a.axvline(0, color=C["MUTED2"], lw=1)
    a.set_yticks(y); a.set_yticklabels([sn(x) for x in d.index], fontsize=10.5)
    for lab in a.get_yticklabels():
        hl = lab.get_text() == "Feyenoord"; lab.set_color(C["CORAL"] if hl else C["CREAM"])
        if hl: lab.set_path_effects(S.bold(10.5, C["CORAL"]))
    a.set_xlim(-11, 12); grid(a); a.set_xlabel("Goals conceded - PSxG faced", color=C["MUTED2"], fontsize=10)
    a.text(0.98, 0.04, "keepers and finishing against\ncost these teams goals", transform=a.transAxes, ha="right", fontsize=9, color=C["MUTED"])
    a.text(0.02, 0.96, "saved more than expected", transform=a.transAxes, ha="left", va="top", fontsize=9, color=C["TEAL"])
    save(fig, "05_goals_vs_psxg_conceded")

# 6 Shots conceded map
def half_pitch(a):
    lc = C["MUTED"]; lw = 1.2
    a.plot([0, 52.5, 52.5, 0, 0], [-34, -34, 34, 34, -34], color=lc, lw=lw)
    a.plot([52.5 - 16.5, 52.5 - 16.5, 52.5], [-20.16, 20.16, 20.16], color=lc, lw=lw); a.plot([52.5 - 16.5, 52.5], [-20.16, -20.16], color=lc, lw=lw)
    a.plot([52.5 - 5.5, 52.5 - 5.5, 52.5], [-9.16, 9.16, 9.16], color=lc, lw=lw); a.plot([52.5 - 5.5, 52.5], [-9.16, -9.16], color=lc, lw=lw)
    a.plot([52.5, 52.5], [-3.66, 3.66], color=C["CREAM"], lw=3)
    a.scatter(52.5 - 11, 0, s=6, color=lc)
    a.add_patch(Arc((52.5 - 11, 0), 18.3, 18.3, theta1=127, theta2=233, color=lc, lw=lw))
    a.add_patch(Arc((0, 0), 18.3, 18.3, theta1=-90, theta2=90, color=lc, lw=lw))
    a.set_xlim(14, 54); a.set_ylim(-35, 35); a.set_aspect("equal"); a.axis("off")

def c6():
    w, h = 13, 6.5
    S.SOURCE = "Data: IMPECT | Eredivisie 2026-2027 to 6 Dec | xDanger 3.1 shot model"
    c = sh[sh.squad_against == FID]
    fig, bg = S.setup(w, h, "Feyenoord | shots conceded", "Feyenoord shots conceded: few chances, many goals",
                      f"{len(c)} shots against, {c.m1.sum():.1f} xG, {c.goal.sum()} goals. 2nd-lowest xG per shot allowed in the league (0.100).")
    for k, (lab, sel) in enumerate([("Open play and transitions", c.set_piece == 0), ("Set pieces", c.set_piece == 1)]):
        a = fig.add_axes([(0.6 + k * 6.2) / w, 1.2 / h, 5.8 / w, 3.1 / h]); a.set_facecolor(C["CANVAS"])
        a.set_xlim(14, 54); a.set_ylim(-35, 35)
        d = c[sel]
        a.plot([], [])
        # rotate: goal at top
        def rot(df): return df.y.values, df.x.values
        a.cla(); a.set_facecolor(C["CANVAS"])
        lc = C["MUTED"]; lw = 1.2
        def L(xs, ys, **kw): a.plot(ys, xs, **kw)
        L([0, 52.5, 52.5, 0], [-34, -34, 34, 34], color=lc, lw=lw)
        L([52.5, 36, 36, 52.5], [-20.16, -20.16, 20.16, 20.16], color=lc, lw=lw)
        L([52.5, 47, 47, 52.5], [-9.16, -9.16, 9.16, 9.16], color=lc, lw=lw)
        a.plot([-3.66, 3.66], [52.5, 52.5], color=C["CREAM"], lw=3)
        a.add_patch(Arc((0, 41.5), 18.3, 18.3, theta1=217, theta2=323, color=lc, lw=lw))
        ng, gg = d[d.goal == 0], d[d.goal == 1]
        a.scatter(-ng.y, ng.x, s=ng.m1 * 900 + 12, facecolor="none", edgecolor=C["BLUE"], lw=1.1, alpha=.75, zorder=3)
        a.scatter(-gg.y, gg.x, s=gg.m1 * 900 + 12, color=C["CORAL"], edgecolor=C["CANVAS"], lw=1, zorder=4)
        a.set_xlim(-35, 35); a.set_ylim(18, 54); a.set_aspect("equal"); a.axis("off")
        a.text(-34, 53.6, lab.upper(), fontsize=10.5, color=C["CORAL"], **B(10.5, C["CORAL"]))
        a.text(-33, 20, f"{len(d)} shots | {d.m1.sum():.1f} xG | {d.goal.sum()} goals", fontsize=10, color=C["CREAM"])
    bg.scatter(w - 3.8, 4.55, s=120, color=C["CORAL"]); bg.text(w - 3.6, 4.55, "Goal", va="center", fontsize=9.5, color=C["CREAM"])
    bg.scatter(w - 2.7, 4.55, s=120, facecolor="none", edgecolor=C["BLUE"]); bg.text(w - 2.5, 4.55, "No goal (size = xG)", va="center", fontsize=9.5, color=C["CREAM"])
    save(fig, "06_feyenoord_shots_conceded")

import sys
for fn in (c1, c2, c3, c4, c5, c6):
    if len(sys.argv)<2 or fn.__name__ in sys.argv[1:]: fn()
