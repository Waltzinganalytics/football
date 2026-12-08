import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle, FancyArrowPatch
from xdanger.reports import style as S
from delta import strip, DH
S.use("fog", source="Data: IMPECT", author="Marc Lamberts"); C = S.colors()
OUT = "build"
SRC = "Data: IMPECT | Eredivisie 2026-2027, 134 matches to 6 Dec | xDanger 3.1 | definitions on the last page"
FID, F = 405, "Feyenoord Rotterdam"
X = pd.read_csv("out/attack_team_matches.csv"); R = pd.read_csv("out/feyenoord_attack_profile.csv").set_index("metric")
p = pd.read_parquet("out/passes_tagged.parquet"); mv = pd.read_parquet("out/moves_tagged.parquet")
du = pd.read_parquet("out/aerials.parquet"); zn = pd.read_parquet("out/zones.parquet")
fm = X[X.team == F].sort_values("date"); FIRST = set(fm.match_id.iloc[:9]); LAST = set(fm.match_id.iloc[9:])
B = lambda s, c: dict(path_effects=S.bold(s, c))
def save(fig, name): fig.savefig(f"{OUT}/{name}.png", dpi=200, facecolor=C["CANVAS"]); plt.close(fig); print(name)

def pitch(a, half=False, lc=None, lw=1.1):
    lc = lc or C["MUTED"]
    L = lambda xs, ys: a.plot(xs, ys, color=lc, lw=lw, zorder=1)
    L([-52.5, 52.5, 52.5, -52.5, -52.5], [-34, -34, 34, 34, -34]); L([0, 0], [-34, 34])
    for s in (1, -1):
        L([s * 52.5, s * 36, s * 36, s * 52.5], [-20.16, -20.16, 20.16, 20.16])
        L([s * 52.5, s * 47, s * 47, s * 52.5], [-9.16, -9.16, 9.16, 9.16])
        a.scatter(s * 41.5, 0, s=5, color=lc, zorder=1)
        a.add_patch(Arc((s * 41.5, 0), 18.3, 18.3, theta1=(127 if s > 0 else -53), theta2=(233 if s > 0 else 53), color=lc, lw=lw))
    a.add_patch(Arc((0, 0), 18.3, 18.3, color=lc, lw=lw))
    a.set_xlim(-2 if half else -54, 54); a.set_ylim(-35.5, 35.5); a.set_aspect("equal"); a.axis("off")
    a.annotate("", xy=(30, -38.5), xytext=(10, -38.5), arrowprops=dict(arrowstyle="->", color=C["MUTED"], lw=1), annotation_clip=False)

def vpitch(a, lc=None, lw=1.1):
    lc = lc or C["MUTED"]
    L = lambda xs, ys: a.plot([-y for y in ys], xs, color=lc, lw=lw, zorder=1)
    L([0, 52.5, 52.5, 0, 0], [-34, -34, 34, 34, -34])
    L([52.5, 36, 36, 52.5], [-20.16, -20.16, 20.16, 20.16]); L([52.5, 47, 47, 52.5], [-9.16, -9.16, 9.16, 9.16])
    a.plot([-3.66, 3.66], [52.5, 52.5], color=C["CREAM"], lw=3, zorder=1)
    a.scatter(0, 41.5, s=5, color=lc); a.add_patch(Arc((0, 41.5), 18.3, 18.3, theta1=217, theta2=323, color=lc, lw=lw))
    a.add_patch(Arc((0, 0), 18.3, 18.3, theta1=0, theta2=180, color=lc, lw=lw))
    a.set_xlim(-35, 35); a.set_ylim(-1, 54); a.set_aspect("equal"); a.axis("off")

def vline(a, r, col, lw, alpha=.8, arrow=True, z=3):
    x0, y0, x1, y1 = -r.y, r.x, -r.end_y, r.end_x
    if y0 < 0:  # clip start to halfway line
        t = (0 - y0) / (y1 - y0) if y1 != y0 else 0; x0, y0 = x0 + t * (x1 - x0), 0
    if arrow: a.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, alpha=alpha, shrinkA=0, shrinkB=0, mutation_scale=7), zorder=z)
    else: a.plot([x0, x1], [y0, y1], color=col, lw=lw, alpha=alpha, zorder=z)

def pax(fig, w, h, l, b, wd, ht):
    a = fig.add_axes([l / w, b / h, wd / w, ht / h]); a.set_facecolor(C["CANVAS"]); return a

def lbl(a, x, y, s, size=10.5, color=None, **kw):
    color = color or C["CORAL"]; a.text(x, y, s, fontsize=size, color=color, **B(size, color), **kw)

# 07 profile overview
def c7():
    w, h = 13, 14.2
    S.SOURCE = SRC
    groups = [("CHANCE CREATION", [("key_passes", "Shot assists (key passes)"), ("xa", "xA (xG of assisted shots)"), ("through", "Through balls completed"), ("through_xa", "Through ball xA"), ("cutbacks", "Cutbacks"), ("crosses", "Open-play crosses"), ("cross_cmp_pct", "Cross completion %"), ("cross_xa", "Cross xA")]),
              ("ENTRIES AND ZONES", [("f3_entries", "Final third entries"), ("f3_centre", "  through the centre"), ("f3_hs", "  through the half spaces"), ("f3_wide", "  out wide"), ("box_entries", "Box entries"), ("z14_actions", "Zone 14 actions"), ("z14_xd", "Zone 14 xDanger added"), ("hs_receptions", "Half-space receptions (final third)"), ("hs_xd", "Half-space xDanger added")]),
              ("SET PIECES AND AERIALS", [("sp_xg", "Set-piece xG for"), ("sp_xg_against", "Set-piece xG against"), ("sp_goals_against", "Set-piece goals against"), ("aerial_won", "Aerial duels won"), ("aerial_pct", "Aerial duel win %"), ("aerial_f3_pct", "Aerial win % in final third")])]
    fig, bg = S.setup(w, h, "Feyenoord | attacking profile", "Feyenoord attacking metrics against the league",
                      "Rank in the Eredivisie (dot), and the value per match: season, league average, first 9 matches, last 6 matches.")
    top = h - 2.45; rowh = 0.355; L0, bar0, bar1 = 0.65, 4.2, 8.0
    cols = [("SEASON", 8.65), ("LEAGUE", 9.65), ("FIRST 9", 10.75), ("LAST 6", 11.85)]
    for t_, x_ in cols: bg.text(x_, top, t_, fontsize=8.5, color=C["MUTED2"], ha="center", **B(8.5, C["MUTED2"]))
    bg.text(bar0, top, "RANK 1", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"])); bg.text(bar1, top, "18", fontsize=8.5, color=C["MUTED2"], ha="right", **B(8.5, C["MUTED2"]))
    y = top - 0.42
    pct = {"cross_cmp_pct", "aerial_pct", "aerial_f3_pct"}
    fmt = lambda m, v: f"{v*100:.0f}%" if m in pct else (f"{v:.2f}" if abs(v) < 10 else f"{v:.1f}")
    for gname, items in groups:
        bg.text(L0, y, gname, fontsize=9.5, color=C["CORAL"], **B(9.5, C["CORAL"])); y -= rowh
        for m, lab in items:
            r = R.loc[m]
            bg.text(L0 + 0.1, y, lab, fontsize=10, color=C["CREAM"], va="center")
            bg.plot([bar0, bar1], [y, y], color=C["TRACK"], lw=7, solid_capstyle="round", zorder=1)
            xr = bar0 + (r["rank"] - 1) / 17 * (bar1 - bar0)
            col = C["TEAL"] if r["rank"] <= 6 else (C["GOLD"] if r["rank"] <= 12 else C["CORAL"])
            bg.scatter(xr, y, s=120, color=col, zorder=3, edgecolor=C["CANVAS"], lw=1)
            bg.text(xr, y, f"{int(r['rank'])}", fontsize=6.5, color=C["CANVAS"], ha="center", va="center", zorder=4, **B(6.5, C["CANVAS"]))
            low = m in ("sp_xg_against", "sp_goals_against")
            worse = (r.last6 > r.first9) if low else (r.last6 < r.first9)
            for (t_, x_), v, c_ in zip(cols, [r.fey, r.league, r.first9, r.last6], [C["CREAM"], C["MUTED2"], C["MUTED2"], C["CORAL"] if worse else C["TEAL"]]):
                bg.text(x_, y, fmt(m, v), fontsize=10, color=c_, ha="center", va="center", **(B(10, c_) if t_ in ("SEASON", "LAST 6") else {}))
            y -= rowh
        y -= 0.18
    bg.text(L0, 0.98, "Last 6 in coral when worse than the first 9, teal when better. Rank dot: teal top 6, gold 7-12, coral 13-18.", fontsize=8.5, color=C["MUTED"])
    save(fig, "07_attacking_profile")

# 08 key passes first 9 vs last 6
TYPES = [("Cross", "is_cross", C["BLUE"]), ("Through ball", "is_through", C["TEAL"]), ("Cutback", "is_cutback", C["PURPLE"]), ("Set piece", None, C["GOLD"]), ("Other pass", "other", C["MUTED"])]
def ptype(df):
    t = np.where(df.set_piece == 1, "Set piece", np.where(df.is_cutback, "Cutback", np.where(df.is_cross, "Cross", np.where(df.is_through, "Through ball", "Other pass"))))
    return t
def c8():
    w, h = 14, 8.6 + DH
    S.SOURCE = SRC
    k = p[(p.squad_id == FID) & p.key_pass].copy(); k["type"] = ptype(k)
    fig, bg = S.setup(w, h, "Feyenoord | shot assists", "Feyenoord shot assists: first 9 matches against the last 6",
                      f"Per match: {R.loc['key_passes','first9']:.1f} shot assists and {R.loc['xa','first9']:.2f} xA in the first 9, {R.loc['key_passes','last6']:.1f} and {R.loc['xa','last6']:.2f} in the last 6. Line width = xG of the shot.")
    strip(bg, C, w, h, [("Shot assists", R.loc["key_passes","first9"], R.loc["key_passes","last6"], 1, "{:.1f}", "pct"), ("xA", R.loc["xa","first9"], R.loc["xa","last6"], 1, "{:.2f}", "pct"), ("xA per shot assist", R.loc["xa_per_kp","first9"], R.loc["xa_per_kp","last6"], 1, "{:.2f}", "pct"), ("Through ball xA", R.loc["through_xa","first9"], R.loc["through_xa","last6"], 1, "{:.2f}", "pct")])
    for j, (lab, ms, n) in enumerate([("FIRST 9 MATCHES", FIRST, 9), ("LAST 6 MATCHES", LAST, 6)]):
        a = pax(fig, w, h, 0.6 + j * 6.6, 1.75, 6.2, 4.45); vpitch(a)
        d = k[(k.match_id.isin(ms)) & (k.end_x > 0)]
        for nm, _, col in TYPES:
            for _, r in d[d.type == nm].iterrows(): vline(a, r, col, 0.6 + r.xg * 6)
        lbl(a, -35, 55.5, lab, 10.5)
        tx = "   ".join(f"{nm} {len(d[d.type==nm])/n:.1f}" for nm, _, _ in TYPES)
        a.text(-35, -4.5, "Per match:  " + tx, fontsize=8.6, color=C["CREAM"])
    for i, (nm, _, col) in enumerate(TYPES):
        bg.plot([0.75 + i * 1.75, 1.05 + i * 1.75], [0.98, 0.98], color=col, lw=3); bg.text(1.12 + i * 1.75, 0.98, nm, va="center", fontsize=9, color=C["CREAM"])
    save(fig, "08_shot_assists")

# 09 crosses
def c9():
    w, h = 14, 8.6 + DH
    S.SOURCE = SRC
    c = p[(p.squad_id == FID) & p.is_cross & p.op]
    fig, bg = S.setup(w, h, "Feyenoord | crosses", "Feyenoord open-play crosses: more of them, fewer arriving",
                      f"Per match: {R.loc['crosses','first9']:.1f} crosses at {R.loc['cross_cmp_pct','first9']*100:.0f}% completion in the first 9, {R.loc['crosses','last6']:.1f} at {R.loc['cross_cmp_pct','last6']*100:.0f}% in the last 6. League: {R.loc['crosses','league']:.1f} at {R.loc['cross_cmp_pct','league']*100:.0f}%.")
    strip(bg, C, w, h, [("Open-play crosses", R.loc["crosses","first9"], R.loc["crosses","last6"], 0, "{:.1f}", "pct"), ("Cross completion", R.loc["cross_cmp_pct","first9"], R.loc["cross_cmp_pct","last6"], 1, "{:.0f}%", "pp"), ("Cross xA", R.loc["cross_xa","first9"], R.loc["cross_xa","last6"], 1, "{:.2f}", "pct")])
    for j, (lab, ms) in enumerate([("FIRST 9 MATCHES", FIRST), ("LAST 6 MATCHES", LAST)]):
        a = pax(fig, w, h, 0.6 + j * 6.6, 1.75, 6.2, 4.45); vpitch(a)
        d = c[c.match_id.isin(ms)]
        for ok, col, al, z in [(False, C["MUTED"], .4, 2), (True, C["TEAL"], .9, 3)]:
            dd = d[d.completed == ok]
            for _, r in dd.iterrows(): vline(a, r, col, 1.2 if ok else .7, al, arrow=False, z=z)
            a.scatter(-dd.end_y, dd.end_x, s=12, color=col, alpha=al, zorder=z + 1)
        kp = d[d.key_pass]; a.scatter(-kp.end_y, kp.end_x, s=60, facecolor="none", edgecolor=C["CORAL"], lw=1.4, zorder=5)
        lbl(a, -35, 55.5, lab)
        a.text(-35, -4.5, f"{len(d)} crosses | {d.completed.sum()} completed | {d.key_pass.sum()} led straight to a shot | {d.xg.sum():.2f} xA", fontsize=9, color=C["CREAM"])
    for i, (t_, col, kind) in enumerate([("Completed", C["TEAL"], "l"), ("Not completed", C["MUTED"], "l"), ("Shot assist", C["CORAL"], "o")]):
        x0 = 0.75 + i * 2.2
        if kind == "l": bg.plot([x0, x0 + 0.3], [0.98, 0.98], color=col, lw=2.5)
        else: bg.scatter(x0 + 0.15, 0.98, s=60, facecolor="none", edgecolor=col, lw=1.4)
        bg.text(x0 + 0.4, 0.98, t_, va="center", fontsize=9, color=C["CREAM"])
    save(fig, "09_crosses")

# 10 through balls and cutbacks
def c10():
    w, h = 14, 8.6 + DH
    S.SOURCE = SRC
    t = p[(p.squad_id == FID) & p.is_through]; cb = p[(p.squad_id == FID) & p.is_cutback]
    fig, bg = S.setup(w, h, "Feyenoord | through balls and cutbacks", "Feyenoord through balls and cutbacks",
                      f"Through balls: {R.loc['through','fey']:.1f} per match (1st in the league), {R.loc['through','first9']:.1f} in the first 9, {R.loc['through','last6']:.1f} in the last 6. Cutbacks: {R.loc['cutbacks','fey']:.2f} per match (3rd).")
    strip(bg, C, w, h, [("Through balls", R.loc["through","first9"], R.loc["through","last6"], 1, "{:.1f}", "pct"), ("Through ball xA", R.loc["through_xa","first9"], R.loc["through_xa","last6"], 1, "{:.2f}", "pct"), ("Cutbacks", R.loc["cutbacks","first9"], R.loc["cutbacks","last6"], 1, "{:.1f}", "pct"), ("Cutback xA", R.loc["cutback_xa","first9"], R.loc["cutback_xa","last6"], 1, "{:.2f}", "pct")])
    for j, (lab, d) in enumerate([("THROUGH BALLS", t), ("CUTBACKS", cb)]):
        a = pax(fig, w, h, 0.6 + j * 6.6, 1.75, 6.2, 4.45); vpitch(a)
        for _, r in d.iterrows():
            col = C["CORAL"] if r.match_id in LAST else C["BLUE"]
            vline(a, r, col, 1.0 if not r.key_pass else 2.4)
        lbl(a, -35, 55.5, lab)
        n1, n2 = d.match_id.isin(FIRST).sum(), d.match_id.isin(LAST).sum()
        a.text(-35, -4.5, f"{len(d)} in total | first 9: {n1/9:.1f} per match | last 6: {n2/6:.1f} per match | {d.key_pass.sum()} shot assists, {d.xg.sum():.2f} xA", fontsize=9, color=C["CREAM"])
    for i, (t_, col) in enumerate([("First 9 matches", C["BLUE"]), ("Last 6 matches", C["CORAL"]), ("Thick = shot assist", C["MUTED2"])]):
        bg.plot([0.75 + i * 2.4, 1.05 + i * 2.4], [0.98, 0.98], color=col, lw=2.5 if i < 2 else 1); bg.text(1.12 + i * 2.4, 0.98, t_, va="center", fontsize=9, color=C["CREAM"])
    save(fig, "10_through_balls_cutbacks")

# 11 final third entries by lane
def c11():
    w, h = 14, 8.6 + DH
    S.SOURCE = SRC
    fig, bg = S.setup(w, h, "Feyenoord | final third entries", "Feyenoord final third entries by lane",
                      f"Entries per match rose from {R.loc['f3_entries','first9']:.1f} to {R.loc['f3_entries','last6']:.1f}, but box entries fell from {R.loc['box_entries','first9']:.1f} to {R.loc['box_entries','last6']:.1f}. The extra entries all came out wide.")
    strip(bg, C, w, h, [("Final third entries", R.loc["f3_entries","first9"], R.loc["f3_entries","last6"], 0, "{:.1f}", "pct"), ("Entries out wide", R.loc["f3_wide","first9"], R.loc["f3_wide","last6"], 0, "{:.1f}", "pct"), ("Box entries", R.loc["box_entries","first9"], R.loc["box_entries","last6"], 1, "{:.1f}", "pct"), ("Entries reaching the box", R.loc["box_per_f3","first9"], R.loc["box_per_f3","last6"], 1, "{:.0f}%", "pp")])
    a = pax(fig, w, h, 0.6, 1.3, 6.9, 5.0); vpitch(a)
    a.plot([-34, 34], [17.5, 17.5], color=C["CORAL"], lw=1.2, ls="--", zorder=1)
    e = mv[(mv.squad_id == FID) & mv.f3_entry]
    lanes = [("WIDE\nLEFT", "Wide left", 20.16, 34), ("HALF\nSPACE L", "Half space left", 9.16, 20.16), ("CENTRE", "Centre", -9.16, 9.16), ("HALF\nSPACE R", "Half space right", -20.16, -9.16), ("WIDE\nRIGHT", "Wide right", -34, -20.16)]
    vals = []
    for short, nm, y0, y1 in lanes:
        sel = lambda d: ((d.end_y > y0) & (d.end_y <= y1)) if nm != "Centre" else (d.end_y.abs() <= 9.16)
        d = e[sel(e)]; v1 = d.match_id.isin(FIRST).sum() / 9; v2 = d.match_id.isin(LAST).sum() / 6
        vl = mv[mv.f3_entry & sel(mv)].shape[0] / 268
        vals.append((nm, v1, v2, vl))
        col = C["CORAL"] if v2 > v1 * 1.15 else (C["BLUE"] if v2 < v1 * 0.85 else C["MUTED2"])
        a.add_patch(Rectangle((-y1, 17.5), y1 - y0, 35, color=col, alpha=.10 + min(0.25, abs(v2 - v1) / 25), lw=0, zorder=0))
        xm = -(y0 + y1) / 2
        a.text(xm, 39.2, short, ha="center", va="center", fontsize=7.5, color=C["MUTED2"], **B(7.5, C["MUTED2"]))
        a.text(xm, 33, f"{v2:.1f}", ha="center", fontsize=15, color=col, **B(15, col))
        a.text(xm, 28.5, f"from {v1:.1f}", ha="center", fontsize=8.5, color=C["MUTED2"])
    a.text(-34, 55.5, "LAST 6 MATCHES PER MATCH, AGAINST THE FIRST 9", fontsize=9, color=C["CORAL"], **B(9, C["CORAL"]))
    b = fig.add_axes([9.4 / w, 1.5 / h, 3.8 / w, 4.6 / h]); b.set_facecolor(C["CANVAS"])
    for s_ in b.spines.values(): s_.set_visible(False)
    y = np.arange(len(vals))[::-1]
    for yi, (nm, v1, v2, vl) in zip(y, vals):
        for k_, (vv, cc) in enumerate([(v1, C["BLUE"]), (v2, C["CORAL"]), (vl, C["MUTED"])]):
            b.barh(yi + 0.25 - k_ * 0.25, vv, height=0.22, color=cc)
            b.text(vv + 0.3, yi + 0.25 - k_ * 0.25, f"{vv:.1f}", va="center", fontsize=8, color=cc)
    b.set_yticks(y); b.set_yticklabels([v[0] for v in vals], fontsize=9.5, color=C["CREAM"]); b.tick_params(length=0, colors=C["MUTED2"], labelsize=8.5)
    b.set_xlim(0, 22); b.grid(axis="x", color=C["HAIR"], lw=.8); b.set_axisbelow(True)
    b.set_title("PER MATCH, BY LANE", loc="left", fontsize=9, color=C["MUTED2"], **B(9, C["MUTED2"]))
    for i, (t_, col) in enumerate([("First 9", C["BLUE"]), ("Last 6", C["CORAL"]), ("League", C["MUTED"])]):
        bg.add_patch(Rectangle((8.6 + i * 1.25, 0.95), 0.22, 0.16, color=col)); bg.text(8.9 + i * 1.25, 1.03, t_, va="center", fontsize=9, color=C["CREAM"])
    save(fig, "11_final_third_entries")

# 12 zone 14 and half spaces
def c12():
    w, h = 14, 8.6 + DH
    S.SOURCE = SRC
    z = zn[zn.squad_id == FID]
    fig, bg = S.setup(w, h, "Feyenoord | zone 14 and half spaces", "Feyenoord in zone 14 and the half spaces",
                      f"Zone 14: {R.loc['z14_actions','fey']:.0f} actions per match (4th) but the lowest xDanger added in the league. Half-space xDanger added fell from {R.loc['hs_xd','first9']:.2f} to {R.loc['hs_xd','last6']:.2f} per match.")
    strip(bg, C, w, h, [("Zone 14 actions", R.loc["z14_actions","first9"], R.loc["z14_actions","last6"], 1, "{:.1f}", "pct"), ("Zone 14 xDanger added", R.loc["z14_xd","first9"], R.loc["z14_xd","last6"], 1, "{:+.2f}", "abs"), ("Half-space receptions", R.loc["hs_receptions","first9"], R.loc["hs_receptions","last6"], 1, "{:.1f}", "pct"), ("Half-space xDanger added", R.loc["hs_xd","first9"], R.loc["hs_xd","last6"], 1, "{:+.2f}", "abs")])
    a = pax(fig, w, h, 0.6, 1.3, 6.9, 5.0); vpitch(a)
    d = z[z.x >= 0]
    hb = a.hexbin(-d.y, d.x, gridsize=(12, 9), extent=(-34, 34, 0, 52.5), cmap=matplotlib.colors.LinearSegmentedColormap.from_list("f", [C["CANVAS"], C["BLUE"]]), mincnt=1, alpha=.7, zorder=2, linewidths=0)
    hb.set_clip_path(Rectangle((-34, 0), 68, 52.5, transform=a.transData))
    a.add_patch(Rectangle((-11.33, 17.5), 22.66, 18.5, fill=False, ec=C["CORAL"], lw=2, zorder=4))
    for s in (1, -1): a.add_patch(Rectangle((9.16 if s > 0 else -20.16, 17.5), 11, 35, fill=False, ec=C["BLUE"], lw=1.6, ls="--", zorder=4))
    a.text(0, 21, "ZONE 14", ha="center", fontsize=10, color=C["CORAL"], zorder=5, **B(10, C["CORAL"]))
    for s in (1, -1): a.text(s * 14.66, 14.5, "HALF\nSPACE", ha="center", va="top", fontsize=7.5, color=C["BLUE"], zorder=5)
    rows = [("Zone 14 actions", "z14_actions", "{:.1f}"), ("Zone 14 xDanger added", "z14_xd", "{:+.2f}"), ("Half-space receptions", "hs_receptions", "{:.1f}"), ("Half-space xDanger added", "hs_xd", "{:+.2f}"), ("Box entries", "box_entries", "{:.1f}")]
    x0 = 8.6; yy = h - 2.6 - DH
    for t_, xx in [("FIRST 9", x0 + 2.25), ("LAST 6", x0 + 3.15), ("LEAGUE", x0 + 4.0)]: bg.text(xx, yy, t_, ha="center", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"]))
    yy -= 0.6
    for lab, m, f_ in rows:
        r = R.loc[m]; bg.text(x0, yy, lab, fontsize=10, color=C["CREAM"], va="center")
        c_ = C["CORAL"] if r.last6 < r.first9 else C["TEAL"]
        bg.text(x0 + 2.25, yy, f_.format(r.first9), ha="center", va="center", fontsize=11, color=C["MUTED2"])
        bg.text(x0 + 3.15, yy, f_.format(r.last6), ha="center", va="center", fontsize=11, color=c_, **B(11, c_))
        bg.text(x0 + 4.0, yy, f_.format(r.league), ha="center", va="center", fontsize=11, color=C["MUTED"])
        bg.plot([x0, x0 + 4.35], [yy - 0.38, yy - 0.38], color=C["HAIR"], lw=.8)
        yy -= 0.78
    bg.text(x0, yy - 0.05, "Per match. Hexes: where Feyenoord's open-play\nactions in these zones happen (season).", fontsize=8.5, color=C["MUTED"], va="top")
    save(fig, "12_zone14_half_spaces")

# 13 set pieces
def c13():
    w, h = 14, 7.6 + DH
    S.SOURCE = SRC
    fig, bg = S.setup(w, h, "Feyenoord | set pieces", "Feyenoord set pieces for and against",
                      f"Set-piece xG against rose from {R.loc['sp_xg_against','first9']:.2f} to {R.loc['sp_xg_against','last6']:.2f} per match. 3 of the 4 set-piece goals conceded came in the last 6.")
    strip(bg, C, w, h, [("Set-piece xG against", R.loc["sp_xg_against","first9"], R.loc["sp_xg_against","last6"], -1, "{:.2f}", "pct"), ("Set-piece goals against", R.loc["sp_goals_against","first9"], R.loc["sp_goals_against","last6"], -1, "{:.2f}", "pct"), ("Set-piece xG for", R.loc["sp_xg","first9"], R.loc["sp_xg","last6"], 1, "{:.2f}", "pct"), ("Set-piece goals for", R.loc["sp_goals","first9"], R.loc["sp_goals","last6"], 1, "{:.2f}", "pct")])
    a = S.plot_axes(fig, w, h, 3.0, 1.3, 1.0, 2.4 + DH)
    rows = [("Set-piece xG for", "sp_xg"), ("Set-piece xDanger for", "sp_xd"), ("Set-piece goals for", "sp_goals"), ("Set-piece xG against", "sp_xg_against"), ("Set-piece xDanger against", "sp_xd_against"), ("Set-piece goals against", "sp_goals_against")]
    y = np.arange(len(rows))[::-1]
    for yi, (lab, m) in zip(y, rows):
        r = R.loc[m]
        for k_, (v, col) in enumerate([(r.first9, C["BLUE"]), (r.last6, C["CORAL"]), (r.league, C["MUTED"])]):
            a.barh(yi + 0.25 - k_ * 0.25, v, height=0.22, color=col)
            a.text(v + 0.01, yi + 0.25 - k_ * 0.25, f"{v:.2f}", va="center", fontsize=8.5, color=col)
    a.set_yticks(y); a.set_yticklabels([r[0] for r in rows], fontsize=10.5, color=C["CREAM"])
    a.axhline(2.5, color=C["HAIR"], lw=1.2); a.grid(axis="x", color=C["HAIR"], lw=.8); a.set_axisbelow(True); a.set_xlim(0, 0.85)
    a.set_xlabel("Per match", color=C["MUTED2"], fontsize=10)
    for i, (t_, col) in enumerate([("First 9", C["BLUE"]), ("Last 6", C["CORAL"]), ("League average", C["MUTED"])]):
        bg.add_patch(Rectangle((6.9 + i * 1.3, h - 2.27 - DH), 0.22, 0.16, color=col)); bg.text(7.2 + i * 1.3, h - 2.19 - DH, t_, va="center", fontsize=9, color=C["CREAM"])
    save(fig, "13_set_pieces")

# 14 aerial duels
def c14():
    w, h = 14, 8.2 + DH
    S.SOURCE = SRC
    won = du[du.squad_id == FID]; lost = du[du.opp_id == FID].assign(x=lambda d: -d.x, y=lambda d: -d.y)
    def third(d): return pd.cut(d.x, [-60, -17.5, 17.5, 60], labels=["Own third", "Middle third", "Final third"])
    w3 = third(won).value_counts(); l3 = third(lost).value_counts()
    alld = du.copy(); alld["third"] = third(alld)
    lgp = {t: (alld.third == t).sum() for t in ["Own third", "Middle third", "Final third"]}
    fig, bg = S.setup(w, h, "Feyenoord | aerial duels", "Feyenoord aerial duels by area",
                      f"Feyenoord win {R.loc['aerial_pct','fey']*100:.0f}% of aerial duels overall and {R.loc['aerial_f3_pct','fey']*100:.0f}% in the final third (rank {int(R.loc['aerial_f3_pct','rank'])}), from {R.loc['aerial_won','fey']+X[X.team==F].aerial_lost.mean():.1f} duels per match.")
    strip(bg, C, w, h, [("Aerial duels won", R.loc["aerial_won","first9"], R.loc["aerial_won","last6"], 1, "{:.1f}", "pct"), ("Aerial win rate", R.loc["aerial_pct","first9"], R.loc["aerial_pct","last6"], 1, "{:.0f}%", "pp"), ("Final-third aerial win rate", R.loc["aerial_f3_pct","first9"], R.loc["aerial_f3_pct","last6"], 1, "{:.0f}%", "pp")])
    a = pax(fig, w, h, 0.55, 1.45, 8.2, 4.55); pitch(a)
    a.scatter(lost.x, lost.y, s=22, color=C["CORAL"], alpha=.55, zorder=2, lw=0)
    a.scatter(won.x, won.y, s=22, color=C["TEAL"], alpha=.75, zorder=3, lw=0)
    for x0, x1 in [(-52.5, -17.5), (-17.5, 17.5), (17.5, 52.5)]: a.axvline(x0, color=C["HAIR"], lw=1, zorder=0)
    yy = h - 2.75 - DH
    bg.text(9.4, yy, "WIN %", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"])); bg.text(11.6, yy, "PER MATCH", fontsize=8.5, color=C["MUTED2"], **B(8.5, C["MUTED2"]))
    yy -= 0.6
    for t in ["Final third", "Middle third", "Own third"]:
        wv, lv = w3.get(t, 0), l3.get(t, 0); pc = wv / max(wv + lv, 1)
        bg.text(9.4, yy, t, fontsize=10, color=C["CREAM"], va="center")
        bg.plot([9.4, 11.2], [yy - 0.35, yy - 0.35], color=C["TRACK"], lw=8, solid_capstyle="butt")
        bg.plot([9.4, 9.4 + 1.8 * pc], [yy - 0.35, yy - 0.35], color=C["TEAL"], lw=8, solid_capstyle="butt")
        bg.plot([10.3, 10.3], [yy - 0.5, yy - 0.2], color=C["CREAM"], lw=1)
        bg.text(11.25, yy - 0.35, f"{pc*100:.0f}%", fontsize=10, color=C["TEAL"], va="center", **B(10, C["TEAL"]))
        bg.text(12.3, yy - 0.35, f"{(wv+lv)/15:.1f}", fontsize=10, color=C["CREAM"], va="center")
        yy -= 1.05
    bg.text(9.4, yy + 0.1, "Line at 50%.", fontsize=8.5, color=C["MUTED"])
    for i, (t_, col) in enumerate([("Won", C["TEAL"]), ("Lost", C["CORAL"])]):
        bg.scatter(0.85 + i * 1.2, 0.98, s=50, color=col); bg.text(1.0 + i * 1.2, 0.98, t_, va="center", fontsize=9, color=C["CREAM"])
    save(fig, "14_aerial_duels")

def c15():
    w, h = 13, 18.0
    S.SOURCE = "Data: IMPECT | Eredivisie 2026-2027, 134 matches to 6 Dec | xDanger 3.1 (Waltzing Analytics)"
    fig, bg = S.setup(w, h, "Feyenoord | method", "Definitions", "Pitch is 105 x 68 m, every team attacking left to right. All counts are per team per match.")
    D = [("xG, xDanger", "xDanger 3.1 shot model. xDanger adds rebounds and second balls in the 60 s after a shot. Team totals count each attack once."),
         ("xPts", "Expected points from both teams' attack-level xG (Poisson-binomial). Actual points include own goals."),
         ("PSxG", "Post-shot xG of shots on target (xDanger 3.1 shot model)."),
         ("Shot assist, xA", "Last team pass before a shot in the same possession, within 10 s, by a different player. xA = xG of that shot."),
         ("Cross", "IMPECT HIGH_CROSS or LOW_CROSS in open play. Completed = received by a team-mate."),
         ("Through ball", "Completed open-play ground, chipped or diagonal pass, 10 m+ forward, from outside the box to x 30 m+ within box width, received on a run in behind (IMPECT FDR) or in the box."),
         ("Cutback", "Open-play low pass or cross from x 47 m+ and wide of the 6-yard box, played backwards to the central box (x 36 m+, |y| 11 m or less)."),
         ("Final third entry", "Open-play completed pass or successful dribble starting before and ending past 17.5 m from halfway. Lane = where it ends."),
         ("Box entry", "Open-play completed pass or successful dribble from outside into the penalty box."),
         ("Zone 14", "x 17.5 to 36 m from halfway, central 22.7 m. Actions = open-play actions of the team in possession there."),
         ("Half spaces", "Final third, between the 6-yard box line (9.16 m) and the 18-yard box line (20.16 m) on each side."),
         ("xDanger added", "xDanger 3.1 possession credit (xd_added): change in the chance of scoring before the attack ends."),
         ("Set pieces", "Shots IMPECT flags as set piece: corners, free kicks, throw-ins and their first phase."),
         ("Aerial duels", "IMPECT duel tag AERIAL_DUEL on the winner's action. Win % from season totals."),
         ("Player xG + xA", "Shot xG plus xA per Feyenoord match in each period (not per 90, so absences count as zero)."),
         ("Leads", "A match counts as led once Feyenoord go ahead at any point; points dropped = 3 minus points won. Own goals credited to the right team."),
         ("Scorecards", "Big number = last 6 per match, small number = first 9. Badge = relative change, or the difference for rates (pp) and xDanger added."),
         ("Points distribution", "Exact distribution of total points, built by combining each match's win, draw and loss probabilities from xPts."),
         ("xG per shot, 0.30+ xG", "Average shot xG; and shots worth 0.30 xG or more, the highest-value band of shots."),
         ("Opponent norm", "An opponent's average in its league matches not against Feyenoord. Opponent-adjusted = Feyenoord's value minus that norm."),
         ("Recovery height", "Average x of a team's ball recoveries (interceptions and loose-ball regains), metres from halfway in its own direction of play."),
         ("Pressure, field tilt", "Pressure = IMPECT pressure tag on the pass. Field tilt = a team's share of the final-third passes in the match."),
         ("Phase of play", "IMPECT phase on the shot: settled possession, attacking transition, second ball or set piece."),
         ("Five lanes, route variety", "Wide (|y| over 20.16 m), half-space (9.16 to 20.16 m) and centre on each side. Variety = Shannon entropy of entries over the five lanes, divided by its maximum."),
         ("Concentration", "Top-player and top-three share of a team total. Effective contributors = 1 / sum of squared xG plus xA shares in a match."),
         ("Per 90", "Player totals divided by IMPECT minutes played, times 90."),
         ("Possession length, start", "Seconds from the start of the possession to the shot, and the x of the possession's first action."),
         ("First 9 / last 6", "Matches to 17 Oct against matches from PSV away (25 Oct) to Willem II away (5 Dec).")]
    import textwrap
    y = h - 2.45
    for t_, d_ in D:
        bg.text(0.65, y, t_, fontsize=10, color=C["CORAL"], va="top", **B(10, C["CORAL"]))
        lines = textwrap.wrap(d_, 118)
        for i, ln in enumerate(lines): bg.text(3.1, y - i * 0.24, ln, fontsize=9.5, color=C["CREAM"], va="top")
        y -= 0.24 * len(lines) + 0.2
    save(fig, "23_definitions")

for fn in (c7, c8, c9, c10, c11, c12, c13, c14, c15):
    if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]: fn()
