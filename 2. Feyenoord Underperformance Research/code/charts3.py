import sys, json, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle, FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from xdanger.reports import style as S
from delta import strip, DH
S.use("fog", source="Data: IMPECT", author="Marc Lamberts"); C = S.colors()
OUT = "build"
SRC = "Data: IMPECT | Eredivisie 2026-2027, 134 matches to 6 Dec | xDanger 3.1 | definitions on the last page"
G = "lake/gold/impect/Eredivisie 2026-2027"
FID, F = 405, "Feyenoord Rotterdam"
R = pd.read_csv("out/feyenoord_attack_profile.csv").set_index("metric")
TM = pd.read_csv("out/team_matches.csv"); fm = TM[TM.team == F].sort_values("date").reset_index(drop=True)
FIRST, LAST = set(fm.match_id.iloc[:9]), set(fm.match_id.iloc[9:])
sh = pd.read_parquet(f"{G}/shots.parquet"); p = pd.read_parquet("out/passes_tagged.parquet"); mv = pd.read_parquet("out/moves_tagged.parquet")
B = lambda s, c: dict(path_effects=S.bold(s, c))
SHORT = {"Go Ahead Eagles Deventer": "Go Ahead Eagles", "SC Cambuur Leeuwarden": "Cambuur", "FC Twente Enschede": "Twente", "Feyenoord Rotterdam": "Feyenoord",
         "Excelsior Rotterdam": "Excelsior", "Sparta Rotterdam": "Sparta", "PSV Eindhoven": "PSV", "Ajax Amsterdam": "Ajax", "AZ Alkmaar": "AZ", "SC Heerenveen": "Heerenveen",
         "Fortuna Sittard": "Fortuna Sittard", "FC Groningen": "Groningen", "NEC Nijmegen": "NEC", "PEC Zwolle": "PEC Zwolle", "FC Utrecht": "Utrecht", "SC Telstar": "Telstar",
         "ADO Den Haag": "ADO Den Haag", "Willem II Tilburg": "Willem II"}
sn = lambda x: SHORT.get(x, x)
def save(fig, name): fig.savefig(f"{OUT}/{name}.png", dpi=200, facecolor=C["CANVAS"]); plt.close(fig); print(name)
def pax(fig, w, h, l, b, wd, ht):
    a = fig.add_axes([l / w, b / h, wd / w, ht / h]); a.set_facecolor(C["CANVAS"]); return a
def lbl(a, x, y, s, size=10.5, color=None, **kw):
    color = color or C["CORAL"]; a.text(x, y, s, fontsize=size, color=color, **B(size, color), **kw)
def vpitch(a, lc=None, lw=1.1, ymin=-1):
    lc = lc or C["MUTED"]
    L = lambda xs, ys: a.plot([-y for y in ys], xs, color=lc, lw=lw, zorder=1)
    L([0, 52.5, 52.5, 0, 0], [-34, -34, 34, 34, -34])
    L([52.5, 36, 36, 52.5], [-20.16, -20.16, 20.16, 20.16]); L([52.5, 47, 47, 52.5], [-9.16, -9.16, 9.16, 9.16])
    a.plot([-3.66, 3.66], [52.5, 52.5], color=C["CREAM"], lw=3, zorder=1)
    a.scatter(0, 41.5, s=5, color=lc); a.add_patch(Arc((0, 41.5), 18.3, 18.3, theta1=217, theta2=323, color=lc, lw=lw))
    a.add_patch(Arc((0, 0), 18.3, 18.3, theta1=0, theta2=180, color=lc, lw=lw))
    a.set_xlim(-35, 35); a.set_ylim(ymin, 54); a.set_aspect("equal"); a.axis("off")
def per(df, col=None):
    """per-match value in first 9 and last 6"""
    v = (lambda d: len(d)) if col is None else (lambda d: d[col].sum())
    return v(df[df.match_id.isin(FIRST)]) / 9, v(df[df.match_id.isin(LAST)]) / 6
def legend_dot(bg, x, y, txt, **kw):
    bg.scatter(x, y, **kw); bg.text(x + 0.18, y, txt, va="center", fontsize=9.5, color=C["CREAM"])

# 15 what changed: % change of every metric
def c15():
    w, h = 14, 13.4
    S.SOURCE = SRC
    p1, p2 = fm.iloc[:9], fm.iloc[9:]
    rows = [("RESULTS AND CHANCES", None), ("Points", (p1.pts.mean(), p2.pts.mean(), 1)), ("xPts", (p1.xpts.mean(), p2.xpts.mean(), 1)),
            ("Attack xG for", (p1.attack_xg.mean(), p2.attack_xg.mean(), 1)), ("Attack xG against", (p1.attack_xg_against.mean(), p2.attack_xg_against.mean(), -1)),
            ("Shots", (*per(sh[sh.squad_id == FID]), 1)),
            ("CHANCE CREATION", None)]
    for m, lab, g in [("key_passes", "Shot assists", 1), ("xa", "xA", 1), ("through", "Through balls", 1), ("through_xa", "Through ball xA", 1),
                      ("crosses", "Open-play crosses", 0), ("cross_cmp_pct", "Cross completion %", 1), ("cutbacks", "Cutbacks", 1)]:
        rows.append((lab, (R.loc[m, "first9"], R.loc[m, "last6"], g)))
    rows.append(("ENTRIES AND ZONES", None))
    for m, lab, g in [("f3_entries", "Final third entries", 0), ("f3_wide", "Entries out wide", 0), ("f3_hs", "Entries via half spaces", 1), ("f3_centre", "Entries via centre", 1),
                      ("box_entries", "Box entries", 1), ("z14_actions", "Zone 14 actions", 1), ("hs_receptions", "Half-space receptions", 1), ("hs_xd", "Half-space xDanger added", 1)]:
        rows.append((lab, (R.loc[m, "first9"], R.loc[m, "last6"], g)))
    rows.append(("SET PIECES AND AERIALS", None))
    for m, lab, g in [("sp_xg", "Set-piece xG for", 1), ("sp_goals", "Set-piece goals for", 1), ("sp_xg_against", "Set-piece xG against", -1),
                      ("sp_goals_against", "Set-piece goals against", -1), ("aerial_f3_pct", "Final-third aerial win %", 1)]:
        rows.append((lab, (R.loc[m, "first9"], R.loc[m, "last6"], g)))
    fig, bg = S.setup(w, h, "Feyenoord | what changed", "Every metric, first 9 matches against the last 6",
                      "Change per match from the first 9 matches to the last 6. Coral = worse for Feyenoord, teal = better, blue = neutral (style, not quality).")
    a = pax(fig, w, h, 4.3, 1.25, 6.4, h - 3.6)
    a.set_xlim(-100, 100); n = len(rows); a.set_ylim(n - 0.4, -0.8)
    for s_ in a.spines.values(): s_.set_visible(False)
    a.tick_params(length=0, colors=C["MUTED2"], labelsize=9); a.set_yticks([])
    for v in (-100, -50, 0, 50, 100): a.axvline(v, color=C["MUTED2"] if v == 0 else C["HAIR"], lw=1.2 if v == 0 else .8, zorder=0)
    a.set_xticks([-100, -50, 0, 50, 100]); a.set_xticklabels(["−100%", "−50%", "0", "+50%", "+100%"])
    fmt = lambda v: f"{v*100:.0f}%" if v < 1 and v > 0 and "%" in lab else (f"{v:.2f}" if abs(v) < 10 else f"{v:.1f}")
    for i, (lab, v) in enumerate(rows):
        if v is None:
            a.text(-100, i + 0.1, lab, fontsize=10, color=C["CORAL"], va="center", transform=a.transData, **B(10, C["CORAL"]))
            continue
        v1, v2, g = v; ch = (v2 / v1 - 1) * 100 if v1 else 0
        col = C["BLUE"] if g == 0 else (C["CORAL"] if (ch < 0 if g == 1 else ch > 0) else C["TEAL"])
        a.barh(i, max(-100, min(100, ch)), height=0.62, color=col, zorder=2)
        bg.text(4.15, h - 2.4 - 0 + 0, "", fontsize=1)
        yi = a.transData.transform((0, i)); yy = bg.transData.inverted().transform(yi)[1]
        bg.text(4.15, yy, lab, ha="right", va="center", fontsize=10.5, color=C["CREAM"])
        s = f"{ch:+.0f}%".replace("-", "−")
        bg.text(10.95, yy, s, va="center", fontsize=13, color=col, fontweight="bold", **B(13, col))
        pct = "%" in lab
        f_ = (lambda x: f"{x*100:.0f}%") if pct else (lambda x: f"{x:.2f}" if abs(x) < 10 else f"{x:.1f}")
        bg.text(12.0, yy, f_(v1), va="center", fontsize=10, color=C["MUTED2"])
        bg.text(12.75, yy, f_(v2), va="center", fontsize=10, color=col, **B(10, col))
    top = h - 2.2
    bg.text(10.95, top, "CHANGE", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"]))
    bg.text(12.0, top, "FIRST 9", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"]))
    bg.text(12.75, top, "LAST 6", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"]))
    bg.text(0.65, 0.98, "Bars capped at ±100%. Set-piece goals against went from 0.11 to 0.50 per match (+350%).", fontsize=8.5, color=C["MUTED"])
    save(fig, "15_what_changed")

def shotpanel(a, d, n, lab):
    vpitch(a, ymin=17)
    ng, gg = d[d.goal == 0], d[d.goal == 1]
    a.scatter(-ng.y, ng.x, s=ng.m1 * 900 + 14, facecolor="none", edgecolor=C["BLUE"], lw=1.1, alpha=.75, zorder=3)
    a.scatter(-gg.y, gg.x, s=gg.m1 * 900 + 14, color=C["CORAL"], edgecolor=C["CANVAS"], lw=1, zorder=4)
    lbl(a, -35, 55.3, lab)
    a.text(-33, 19, f"{len(d)/n:.1f} shots | {d.m1.sum()/n:.2f} xG | {d.goal.sum()/n:.2f} goals per match", fontsize=9.5, color=C["CREAM"], zorder=5)

# 16 shots for
def c16():
    w, h = 14, 7.6 + DH
    S.SOURCE = SRC
    d = sh[sh.squad_id == FID]
    d1, d2 = d[d.match_id.isin(FIRST)], d[d.match_id.isin(LAST)]
    box = lambda x: ((x.x >= 36) & (x.y.abs() <= 20.16)).mean()
    fig, bg = S.setup(w, h, "Feyenoord | shots", "Feyenoord shots: first 9 matches against the last 6",
                      f"Shot locations, size = xG. Feyenoord went from {len(d1)/9:.1f} to {len(d2)/6:.1f} shots per match. The share from the box held up; the volume did not.")
    strip(bg, C, w, h, [("Shots per match", len(d1) / 9, len(d2) / 6, 1, "{:.1f}", "pct"), ("Shot xG per match", d1.m1.sum() / 9, d2.m1.sum() / 6, 1, "{:.2f}", "pct"),
                        ("xG per shot", d1.m1.mean(), d2.m1.mean(), 1, "{:.2f}", "pct"), ("Shots from the box", box(d1), box(d2), 1, "{:.0f}%", "pp")])
    for j, (lab, dd, n) in enumerate([("FIRST 9 MATCHES", d1, 9), ("LAST 6 MATCHES", d2, 6)]):
        shotpanel(pax(fig, w, h, 0.6 + j * 6.6, 1.25, 6.2, 4.6), dd, n, lab)
    legend_dot(bg, 0.85, 0.98, "Goal", s=90, color=C["CORAL"]); legend_dot(bg, 1.9, 0.98, "No goal (size = xG)", s=90, facecolor="none", edgecolor=C["BLUE"])
    save(fig, "16_shots_for")

# 17 shots against
def c17():
    w, h = 14, 7.6 + DH
    S.SOURCE = SRC + " | PSxG = post-shot xG"
    d = sh[sh.squad_against == FID]
    d1, d2 = d[d.match_id.isin(FIRST)], d[d.match_id.isin(LAST)]
    gap = lambda x: x.goal.sum() - x.psxg.fillna(0).sum()
    fig, bg = S.setup(w, h, "Feyenoord | shots conceded", "Shots against Feyenoord: first 9 matches against the last 6",
                      f"Opponents got more shots and better ones. Goals above PSxG ran at the same rate in both periods ({gap(d1)/9:+.2f} and {gap(d2)/6:+.2f} per match).")
    strip(bg, C, w, h, [("Shots against", len(d1) / 9, len(d2) / 6, -1, "{:.1f}", "pct"), ("Shot xG against", d1.m1.sum() / 9, d2.m1.sum() / 6, -1, "{:.2f}", "pct"),
                        ("Goals against", d1.goal.sum() / 9, d2.goal.sum() / 6, -1, "{:.2f}", "pct"), ("xG per shot against", d1.m1.mean(), d2.m1.mean(), -1, "{:.2f}", "pct")])
    for j, (lab, dd, n) in enumerate([("FIRST 9 MATCHES", d1, 9), ("LAST 6 MATCHES", d2, 6)]):
        shotpanel(pax(fig, w, h, 0.6 + j * 6.6, 1.25, 6.2, 4.6), dd, n, lab)
    legend_dot(bg, 0.85, 0.98, "Goal conceded", s=90, color=C["CORAL"]); legend_dot(bg, 2.55, 0.98, "No goal (size = xG)", s=90, facecolor="none", edgecolor=C["BLUE"])
    save(fig, "17_shots_against")

# 18 where Feyenoord add danger
def c18():
    w, h = 14, 8.6 + DH
    S.SOURCE = SRC
    d = mv[(mv.squad_id == FID) & (mv.set_piece == 0) & (mv.x >= 0)].copy()
    d1, d2 = d[d.match_id.isin(FIRST)], d[d.match_id.isin(LAST)]
    f3 = lambda x: x[x.x >= 17.5]; cen = lambda x: x[(x.x >= 17.5) & (x.y.abs() <= 20.16)]; wide = lambda x: x[(x.x >= 17.5) & (x.y.abs() > 20.16)]
    fig, bg = S.setup(w, h, "Feyenoord | xDanger added", "Where Feyenoord's passes and dribbles add danger",
                      "xDanger added per match by open-play passes and dribbles in the opponent's half. Teal adds danger, coral loses it.")
    strip(bg, C, w, h, [("xDanger added, final third", f3(d1).xd_added.sum() / 9, f3(d2).xd_added.sum() / 6, 1, "{:+.2f}", "abs"),
                        ("Central lanes", cen(d1).xd_added.sum() / 9, cen(d2).xd_added.sum() / 6, 1, "{:+.2f}", "abs"),
                        ("Wide lanes", wide(d1).xd_added.sum() / 9, wide(d2).xd_added.sum() / 6, 1, "{:+.2f}", "abs")])
    cmap = LinearSegmentedColormap.from_list("d", [C["CORAL"], C["CANVAS"], C["TEAL"]])
    vmax = 0.06
    for j, (lab, dd, n) in enumerate([("FIRST 9 MATCHES", d1, 9), ("LAST 6 MATCHES", d2, 6)]):
        a = pax(fig, w, h, 0.6 + j * 6.6, 1.75, 6.2, 4.45); vpitch(a)
        hb = a.hexbin(-dd.y, dd.x, C=dd.xd_added / n, reduce_C_function=np.sum, gridsize=(11, 8), extent=(-34, 34, 0, 52.5), cmap=cmap,
                      norm=TwoSlopeNorm(0, -vmax, vmax), mincnt=1, zorder=0, linewidths=0.3, edgecolors=C["CANVAS"])
        hb.set_clip_path(Rectangle((-34, 0), 68, 52.5, transform=a.transData))
        lbl(a, -35, 55.5, lab)
        a.text(-35, -4.5, f"Final third: {f3(dd).xd_added.sum()/n:+.2f} per match | central {cen(dd).xd_added.sum()/n:+.2f} | wide {wide(dd).xd_added.sum()/n:+.2f}".replace("-", "−"), fontsize=9.5, color=C["CREAM"])
    ca = fig.add_axes([1.3 / w, 0.95 / h, 3.0 / w, 0.12 / h]); cb = plt.colorbar(hb, cax=ca, orientation="horizontal")
    cb.outline.set_visible(False); ca.tick_params(labelsize=8, colors=C["MUTED2"], length=0); cb.set_ticks([-vmax, 0, vmax]); cb.set_ticklabels(["loses danger", "0", "adds danger"])
    save(fig, "18_xdanger_added_map")

# 19 box entries by origin
def c19():
    w, h = 14, 8.6 + DH
    S.SOURCE = SRC
    d = mv[(mv.squad_id == FID) & mv.box_entry]
    d1, d2 = d[d.match_id.isin(FIRST)], d[d.match_id.isin(LAST)]
    wsh = lambda x: (x.start_lane == "wide").mean()
    LC = {"centre": C["TEAL"], "half-space": C["BLUE"], "wide": C["GOLD"]}
    fig, bg = S.setup(w, h, "Feyenoord | box entries", "Feyenoord box entries by where they start",
                      f"Every open-play pass or dribble into the box. In the last 6, {wsh(d2)*100:.0f}% started out wide, against {wsh(d1)*100:.0f}% in the first 9.")
    strip(bg, C, w, h, [("Box entries", len(d1) / 9, len(d2) / 6, 1, "{:.1f}", "pct"),
                        ("From centre and half spaces", (d1.start_lane != "wide").sum() / 9, (d2.start_lane != "wide").sum() / 6, 1, "{:.1f}", "pct"),
                        ("From wide", (d1.start_lane == "wide").sum() / 9, (d2.start_lane == "wide").sum() / 6, 0, "{:.1f}", "pct"),
                        ("Share from wide", wsh(d1), wsh(d2), 0, "{:.0f}%", "pp")])
    for j, (lab, dd, n) in enumerate([("FIRST 9 MATCHES", d1, 9), ("LAST 6 MATCHES", d2, 6)]):
        a = pax(fig, w, h, 0.6 + j * 6.6, 1.75, 6.2, 4.45); vpitch(a)
        for ln, col in LC.items():
            for _, r in dd[dd.start_lane == ln].iterrows():
                a.annotate("", xy=(-r.end_y, r.end_x), xytext=(-r.y, max(r.x, 0)), arrowprops=dict(arrowstyle="-|>", color=col, lw=0.9, alpha=.75, shrinkA=0, shrinkB=0, mutation_scale=6), zorder=3)
        lbl(a, -35, 55.5, lab)
        a.text(-35, -4.5, "Per match:  " + "   ".join(f"{k.capitalize()} {(dd.start_lane == k).sum()/n:.1f}" for k in LC), fontsize=9.5, color=C["CREAM"])
    for i, (k, col) in enumerate(LC.items()):
        bg.plot([0.75 + i * 2.2, 1.05 + i * 2.2], [0.98, 0.98], color=col, lw=2.5); bg.text(1.12 + i * 2.2, 0.98, f"Starts {k}", va="center", fontsize=9, color=C["CREAM"])
    save(fig, "19_box_entries_origin")

# 20 players
def c20():
    w, h = 14, 9.4 + DH
    S.SOURCE = SRC + " | per team match, not per 90"
    s_ = sh[(sh.squad_id == FID)][["match_id", "player_name", "m1"]].rename(columns={"m1": "v"})
    k_ = p[(p.squad_id == FID) & p.key_pass][["match_id", "player_name", "xg"]].rename(columns={"xg": "v"})
    a_ = pd.concat([s_, k_]); a_["per"] = np.where(a_.match_id.isin(FIRST), "f", "l")
    t = a_.groupby(["player_name", "per"]).v.sum().unstack(fill_value=0); t["f"] /= 9; t["l"] /= 6
    t["tot"] = t.f * 9 + t.l * 6; t = t.sort_values("tot", ascending=False).head(12).iloc[::-1]
    fig, bg = S.setup(w, h, "Feyenoord | players", "xG plus xA per match: who dropped off",
                      "Shot xG plus xA (xG of shots they assisted) per Feyenoord match, first 9 against the last 6. Top 12 players by season total.")
    tot1, tot2 = a_[a_.per == "f"].v.sum() / 9, a_[a_.per == "l"].v.sum() / 6
    top3 = t.sort_values("tot").index[-3:][::-1]
    strip(bg, C, w, h, [("Team xG + xA", tot1, tot2, 1, "{:.2f}", "pct")] + [(nm, t.loc[nm, "f"], t.loc[nm, "l"], 1, "{:.2f}", "pct") for nm in top3])
    a = pax(fig, w, h, 3.4, 1.25, 7.4, h - 5.7)
    for s__ in a.spines.values(): s__.set_visible(False)
    a.tick_params(length=0, colors=C["MUTED2"], labelsize=9)
    y = np.arange(len(t)); a.set_ylim(-0.6, len(t) - 0.4)
    for yi, (nm, r) in zip(y, t.iterrows()):
        col = C["CORAL"] if r.l < r.f else C["TEAL"]
        a.plot([r.f, r.l], [yi, yi], color=col, lw=2.4, zorder=2)
        a.scatter(r.f, yi, s=110, facecolor=C["CANVAS"], edgecolor=C["MUTED2"], lw=2, zorder=3); a.scatter(r.l, yi, s=110, color=col, zorder=4)
        d = r.l - r.f
        bg_y = bg.transData.inverted().transform(a.transData.transform((0, yi)))[1]
        bg.text(11.3, bg_y, f"{d:+.2f}".replace("-", "−"), va="center", fontsize=14, color=col, fontweight="bold", **B(14, col))
        bg.text(12.4, bg_y, f"{r.f:.2f}  →  {r.l:.2f}".replace("→", ">"), va="center", fontsize=9.5, color=C["MUTED2"])
    a.set_yticks(y); a.set_yticklabels(t.index, fontsize=10.5, color=C["CREAM"])
    a.grid(axis="x", color=C["HAIR"], lw=.8); a.set_axisbelow(True); a.set_xlim(0, max(t.f.max(), t.l.max()) * 1.1)
    a.set_xlabel("xG + xA per match", color=C["MUTED2"], fontsize=10)
    yt = h - 4.2
    bg.text(11.3, yt, "CHANGE", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"])); bg.text(12.4, yt, "FIRST 9 > LAST 6", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"]))
    legend_dot(bg, 0.85, 0.98, "First 9", s=80, facecolor=C["CANVAS"], edgecolor=C["MUTED2"], lw=2); legend_dot(bg, 2.0, 0.98, "Last 6 (coral = lower)", s=80, color=C["CORAL"])
    save(fig, "20_player_contributions")

# 21 leads dropped
def goal_timeline(mids):
    rows = []
    for f in glob.glob("data/impect/Eredivisie 2026-2027/*.json"):
        mid = int(f.rsplit("_", 1)[1][:-5])
        if mid not in mids: continue
        d = json.load(open(f)); sq = [s for s in dict.fromkeys(e["squadId"] for e in d) if s is not None][:2]
        for e in d:
            sc = e["squadId"] if e["actionType"] == "GOAL" else ([s for s in sq if s != e["squadId"]][0] if e["action"] == "OWN_GOAL" else None)
            if sc: rows.append(dict(match_id=mid, period=e["periodId"], t=e["gameTime"]["gameTimeInSec"], minute=int(e["gameTime"]["gameTime"].split(":")[0]) + 1, scorer=sc))
    return pd.DataFrame(rows).sort_values(["match_id", "period", "t"])
def c21():
    w, h = 14, 9.2 + DH
    S.SOURCE = SRC
    gl = goal_timeline(set(fm.match_id)); gs = pd.read_csv("out/game_state.csv").sort_values("dropped")
    info = []
    for _, r in fm.iterrows():
        g = gl[gl.match_id == r.match_id]; diff = 0; led = None
        for _, e in g.iterrows():
            diff += 1 if e.scorer == FID else -1
            if diff > 0 and led is None: led = e.minute
        info.append(dict(match_id=r.match_id, opp=sn(r.opp), home=r.home, gf=r.gf, ga=r.ga, pts=r.pts, led_min=led, first=r.match_id in FIRST))
    info = pd.DataFrame(info); dl = info[info.led_min.notna()]
    dr = lambda x: (3 - x.pts).sum()
    fig, bg = S.setup(w, h, "Feyenoord | game state", "Points dropped from winning positions",
                      f"Feyenoord led in {len(dl)} of 15 matches and dropped {dr(dl):.0f} points from them. In the last 6 they led in {(~dl['first']).sum()} and won none.")
    l1, l6 = dl[dl["first"]], dl[~dl["first"]]
    strip(bg, C, w, h, [("Matches with a lead", len(l1) / 9, len(l6) / 6, 0, "{:.0f}%", "pp"), ("Points dropped from a lead", dr(l1) / 9, dr(l6) / 6, -1, "{:.2f}", "pct"),
                        ("Win rate after leading", (l1.pts == 3).mean(), (l6.pts == 3).mean() if len(l6) else 0, 1, "{:.0f}%", "pp")])
    a = pax(fig, w, h, 2.4, 1.25, 4.3, h - 5.7)
    for s__ in a.spines.values(): s__.set_visible(False)
    a.tick_params(length=0, colors=C["MUTED2"], labelsize=9)
    y = np.arange(len(gs))
    a.barh(y, gs.dropped, color=[C["CORAL"] if t_ == F else C["MUTED"] for t_ in gs.team], height=0.62)
    for yi, (_, r) in zip(y, gs.iterrows()):
        hl = r.team == F; col = C["CORAL"] if hl else C["MUTED2"]
        a.text(r.dropped + 0.3, yi, f"{r.dropped:.0f}", va="center", fontsize=9.5, color=col, **(B(9.5, col) if hl else {}))
    a.set_yticks(y); a.set_yticklabels([sn(x) for x in gs.team], fontsize=10)
    for lab in a.get_yticklabels():
        hl = lab.get_text() == "Feyenoord"; lab.set_color(C["CORAL"] if hl else C["CREAM"])
        if hl: lab.set_path_effects(S.bold(10, C["CORAL"]))
    a.grid(axis="x", color=C["HAIR"], lw=.8); a.set_axisbelow(True); a.set_xlabel("Points dropped after leading", color=C["MUTED2"], fontsize=10)
    a.text(0, len(gs) - 0.2, "ALL TEAMS", fontsize=9.5, color=C["MUTED2"], **B(9.5, C["MUTED2"]))
    # right: Feyenoord matches where they led
    x0, yy = 7.6, h - 2.45 - DH
    bg.text(x0, yy, "FEYENOORD MATCHES WITH A LEAD", fontsize=9.5, color=C["CORAL"], **B(9.5, C["CORAL"]))
    for t_, xx in [("LED FROM", x0 + 3.7), ("FINAL", x0 + 4.8), ("PTS", x0 + 5.75)]: bg.text(xx, yy - 0.42, t_, fontsize=8, color=C["MUTED2"], ha="center", **B(8, C["MUTED2"]))
    yy -= 0.82
    for _, r in dl.iterrows():
        col = {3: C["TEAL"], 1: C["GOLD"], 0: C["CORAL"]}[r.pts]
        if r.match_id == min(LAST & set(dl.match_id), default=-1):
            bg.plot([x0, x0 + 6.0], [yy + 0.22, yy + 0.22], color=C["CORAL"], lw=1.2, ls="--"); bg.text(x0, yy, "LAST 6 (from PSV away)", fontsize=8, color=C["CORAL"], va="center", **B(8, C["CORAL"])); yy -= 0.4
        bg.text(x0, yy, f"{r.opp} ({'H' if r.home else 'A'})", fontsize=10, color=C["CREAM"], va="center")
        bg.text(x0 + 3.7, yy, f"{r.led_min:.0f}'", fontsize=10, color=C["MUTED2"], va="center", ha="center")
        bg.text(x0 + 4.8, yy, f"{r.gf}-{r.ga}", fontsize=11, color=col, va="center", ha="center", **B(11, col))
        bg.text(x0 + 5.75, yy, f"{r.pts}", fontsize=11, color=col, va="center", ha="center", **B(11, col))
        yy -= 0.43
    save(fig, "21_leads_dropped")

# 22 every match card
def c22():
    w, h = 14, 10.6 + DH
    S.SOURCE = SRC
    p1, p2 = fm.iloc[:9], fm.iloc[9:]
    fig, bg = S.setup(w, h, "Feyenoord | every match", "Feyenoord's season, match by match",
                      "Score, attack-level xG for and against, and expected points against the points won. Blue frame: first 9 matches. Coral frame: last 6.")
    strip(bg, C, w, h, [("Points per match", p1.pts.mean(), p2.pts.mean(), 1, "{:.2f}", "pct"), ("xPts per match", p1.xpts.mean(), p2.xpts.mean(), 1, "{:.2f}", "pct"),
                        ("Points minus xPts", (p1.pts - p1.xpts).mean(), (p2.pts - p2.xpts).mean(), 1, "{:+.2f}", "abs")])
    cw, chh, gx, gy = 2.42, 1.95, 0.15, 0.2; L0 = 0.65; T0 = h - 2.2 - DH
    for i, r in fm.iterrows():
        row, col_ = divmod(i, 5); x = L0 + col_ * (cw + gx); yt = T0 - row * (chh + gy); y0 = yt - chh
        fr = C["BLUE"] if i < 9 else C["CORAL"]
        rc = {3: C["TEAL"], 1: C["GOLD"], 0: C["CORAL"]}[r.pts]
        bg.add_patch(FancyBboxPatch((x, y0), cw, chh, boxstyle="round,pad=0,rounding_size=0.06", fc="#F5F8F9", ec=fr, lw=2 if i >= 9 else 1.2))
        bg.text(x + 0.15, yt - 0.25, f"{sn(r.opp)} ({'H' if r.home else 'A'})", fontsize=9.5, color=C["CREAM"], va="center", **B(9.5, C["CREAM"]))
        bg.text(x + cw - 0.15, yt - 0.25, f"{r.date[8:10]}-{r.date[5:7]}", fontsize=8, color=C["MUTED"], va="center", ha="right")
        bg.text(x + 0.15, yt - 0.78, f"{r.gf}-{r.ga}", fontsize=24, color=rc, va="center", fontweight="bold", **B(24, rc))
        bg.text(x + cw - 0.15, yt - 0.66, f"xG {r.attack_xg:.2f}", fontsize=9, color=C["TEAL"], va="center", ha="right")
        bg.text(x + cw - 0.15, yt - 0.92, f"xGA {r.attack_xg_against:.2f}", fontsize=9, color=C["CORAL"], va="center", ha="right")
        # xPts vs pts bar
        by = yt - 1.4; bx0, bx1 = x + 0.15, x + cw - 0.15; sc = (bx1 - bx0) / 3
        bg.plot([bx0, bx1], [by, by], color=C["TRACK"], lw=7, solid_capstyle="butt")
        bg.plot([bx0, bx0 + r.xpts * sc], [by, by], color=C["BLUE"], lw=7, solid_capstyle="butt")
        bg.plot([bx0 + r.pts * sc] * 2, [by - 0.13, by + 0.13], color=rc, lw=3)
        bg.text(bx0, by - 0.3, f"xPts {r.xpts:.2f}  |  pts {r.pts}", fontsize=8, color=C["MUTED2"], va="center")
    bg.plot([0.75, 1.05], [0.98, 0.98], color=C["BLUE"], lw=7); bg.text(1.12, 0.98, "xPts (bar, 0 to 3)", va="center", fontsize=9, color=C["CREAM"])
    bg.plot([3.05, 3.05], [0.86, 1.1], color=C["CORAL"], lw=3); bg.text(3.15, 0.98, "Points won", va="center", fontsize=9, color=C["CREAM"])
    save(fig, "22_every_match")

for fn in (c15, c16, c17, c18, c19, c20, c21, c22):
    if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]: fn()
