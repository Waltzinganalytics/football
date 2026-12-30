"""Pitch visuals for the long read. python maps.py <out> <Theme> ...   ONLY=name1,name2 for a subset."""
from rest import *
from sklearn.cluster import KMeans
LR = Path(__file__).resolve().parent; EV = pd.read_parquet(LR / "mp_events.parquet"); EV = EV[EV.x.notna()]
XS = pd.read_parquet(LR / "xd_shots.parquet"); HN_, NE_ = ("2. Bundesliga", "25-26", 45), ("Eredivisie", "26-27", 814)
one = lambda k: EV[(EV.league == k[0]) & (EV.season == k[1]) & (EV.squadId == k[2])]; HV, NV = one(HN_), one(NE_)
F2 = "2. Bundesliga 2025/26 and Eredivisie 2026/27"; NMT = "Titz's Hannover 2025/26", "Schreuder's NEC 2026/27"
last17 = lambda d: d[d.match.isin(sorted(EV[EV.league == d.league.iat[0]].match.unique())[-17:])] if d.match.nunique() > 17 else d
DT = pd.read_parquet(H.parent / "Article/perf.parquet"); DT["match"] = DT.match.astype(int); L17 = set(DT[(DT.Team == HA_) & (DT.season == "25-26")].sort_values("date").tail(17).match); H17 = HV[HV.match.isin(L17)]
def slot(p, s):
    sd = "L" if "LEFT" in str(s) else "R" if "RIGHT" in str(s) else "C"
    return {"GOALKEEPER": "GK", "CENTRAL_DEFENDER": {"L": "LCB", "C": "CB", "R": "RCB"}[sd], "LEFT_WINGBACK_DEFENDER": "LWB", "RIGHT_WINGBACK_DEFENDER": "RWB", "DEFENSE_MIDFIELD": "LCM" if sd == "L" else "RCM", "CENTRAL_MIDFIELD": "LCM" if sd == "L" else "RCM", "ATTACKING_MIDFIELD": "LAM" if sd == "L" else "RAM", "LEFT_WINGER": "LAM", "RIGHT_WINGER": "RAM", "CENTER_FORWARD": "ST"}.get(p)
def net(d):
    d = d.assign(slot=[slot(p, s) for p, s in zip(d.pos, d.side)]).dropna(subset=["slot", "pid"]); n = d.match.nunique(); m = d.groupby(["match", "pid"]).slot.agg(lambda v: v.mode().iat[0])
    o = d[d.type.isin(["PASS", "RECEPTION"]) & (d.phase == "IN_POSSESSION")]; xy = o.groupby("slot")[["x", "y"]].mean(); xy["n"] = o[o.type == "PASS"].groupby("slot").size() / n; c_ = d.assign(k=d.player.str.replace("Dusan Tadic", "Dušan Tadić")).groupby(["slot", "k"]).size().sort_values(ascending=False); nm_ = {}
    for (r_, k_), _ in c_.items():                         # every player once: biggest role first
        if r_ not in nm_ and k_ not in nm_.values(): nm_[r_] = k_
    xy["who"] = pd.Series(nm_)
    p = d[(d.type == "PASS") & d.ok & (d.rectype == "TEAMMATE") & d.rec.notna()].copy(); p["to"] = [m.get((a, b)) for a, b in zip(p.match, p.rec)]; p = p[p.to.notna() & (p.to != p.slot)]; e = p.groupby([[min(a, b) for a, b in zip(p.slot, p.to)], [max(a, b) for a, b in zip(p.slot, p.to)]]).size() / n; return xy, e, n
surn = lambda t: " ".join(t.split(" ")[1:]) or t
def network(k, eye, title, ft, coral=True):
    def f(s):
        xy, e, n = net(k); w, h = 10.2, 9.1; fig, ax, fx, fy = hd(s, w, h, eye, title, "Average position per role in settled possession. Name = most used player, each player shown once.", "Bigger dot = more passes. Thicker line = more passes between two roles (at least 4 per match).", ft, n); px, py = pitch(ax, s, fx, fy, .75, 1.55, 8.7, {}, None, 1); T = ax.transAxes; c = s.CORAL if coral else second(s); mx = e.max()
        for (a, b), v in e.items():
            if v >= 4: ax.plot([px(xy.x[a] + 52.5), px(xy.x[b] + 52.5)], [py(xy.y[a] + 34), py(xy.y[b] + 34)], color=mix(s.CANVAS, s.INK, .25 + .5 * v / mx), lw=.8 + 11 * v / mx, transform=T, zorder=3, solid_capstyle="round")
        for r in xy.itertuples():
            ax.plot([px(r.x + 52.5)], [py(r.y + 34)], "o", ms=15 + 24 * (r.n / xy.n.max()), color=c, mec=s.CANVAS, mew=2, transform=T, zorder=5); up = r.Index not in ("RCB", "RWB", "RCM", "RAM"); d_ = .3 + .17 * (r.n / xy.n.max())
            bold(tx(ax, s, px(r.x + 52.5), py(r.y + 34) + (fy(d_) if up else -fy(d_)), surn(r.who), 10.8, ha="center", zorder=8), s).set_path_effects(halo(s, .5))
        arrow(ax, s, fx, fy); return fig
    return f
def arrow(ax, s, fx, fy, a=3.8, b=6.4, y=1.27): ax.annotate("", (fx(b), fy(y)), (fx(a), fy(y)), xycoords=ax.transAxes, textcoords=ax.transAxes, arrowprops=dict(arrowstyle="-|>", color=s.MUTED2, lw=1.2))
# pressures: carrier position seen by the pressing team
OP = EV[(EV.league == "Eredivisie") & (EV.season == "26-27") & (EV.squadId != 814) & EV.presser.notna()]
PRZ = pd.read_parquet(LR / "mp_press.parquet"); PRZ["hi"] = PRZ.zx >= 3; _h = PRZ[PRZ.league == "Eredivisie"]; _h = _h[_h.season == "26-27"].groupby(["squadId", "hi"]).n.sum().unstack(); HI = 100 * _h[True] / _h.sum(axis=1)
def press(s):
    w, h = 10.2, 9.7; fig, ax, fx, fy = hd(s, w, h, EYE, "Where NEC put pressure on the ball", f"{len(OP):,} moments in which an NEC player pressed an opponent on the ball, 2026/27.", "Brighter = more pressures. NEC play from left to right.", "Eredivisie 2026/27", 17); a = fig.add_axes([.75 / w, 1.55 / h, 8.7 / w, 8.7 * 68 / 105 / h]); from matplotlib.colors import LinearSegmentedColormap as LC
    a.hexbin(-OP.x + 52.5, -OP.y + 34, gridsize=(21, 8), extent=(0, 105, 0, 68), cmap=LC.from_list("p", [mix(s.CANVAS, s.INK, .05), mix(s.CANVAS, s.CORAL, .45), s.CORAL, mix(s.CORAL, "#FFFFFF" if s.CANVAS < "#8" else s.INK, .45)]), edgecolors=s.CANVAS, linewidths=1.6, mincnt=0); a.set_xlim(0, 105); a.set_ylim(0, 68); a.axis("off"); a.set_zorder(0); ax.set_zorder(2); ax.patch.set_alpha(0); pitch(ax, s, fx, fy, .75, 1.55, 8.7, {}, None, 1); arrow(ax, s, fx, fy); T = ax.transAxes
    ax.text(fx(.55), fy(h - 2.02), f"{HI[814]:.0f}%", transform=T, fontsize=19, color=s.CORAL, family=s.SANS, va="center"); tx(ax, s, fx(1.4), fy(h - 2.02), f"of NEC's pressures are in the opponent's half. Eredivisie average: {HI.drop(814).mean():.0f}%.", 11.5); return fig
# average positions
RL = {"GK": "Goalkeeper", "LCB": "Left centre-back", "CB": "Centre-back", "RCB": "Right centre-back", "LWB": "Left wing-back", "RWB": "Right wing-back", "LCM": "Left midfielder", "RCM": "Right midfielder", "LAM": "Left forward", "RAM": "Right forward", "ST": "Striker"}
def avgpos(s):
    A, B_ = net(HV)[0], net(NV)[0]; w, h = 10.2, 9.7; fig, ax, fx, fy = hd(s, w, h, "Imitatio  |  The back three", "Average positions of both teams", "Average position per role when passing or receiving in settled possession.", "The line connects the same role in both teams. Both teams play from left to right.", F2, 51); legend(s, ax, fx, fy, h - 2.05, [(NMT[0], s.CORAL), (NMT[1], second(s))]); px, py = pitch(ax, s, fx, fy, .75, 1.55, 8.7, {}, None, 1); T = ax.transAxes
    for r in RL:
        a, b = A.loc[r], B_.loc[r]; X = [px(a.x + 52.5), px(b.x + 52.5)]; Y = [py(a.y + 34), py(b.y + 34)]; ax.plot(X, Y, color=mix(s.CANVAS, s.INK, .6), lw=2, transform=T, zorder=3)
        for i, c in ((0, s.CORAL), (1, second(s))): ax.plot([X[i]], [Y[i]], "o", ms=19, color=c, mec=s.CANVAS, mew=1.8, transform=T, zorder=5)
        dn = r in ("RCB", "RWB", "RCM", "RAM"); (tx(ax, s, max(X) + fx(.24), sum(Y) / 2, RL[r], 9.8, zorder=8) if r in ("LAM", "RAM") else tx(ax, s, sum(X) / 2, (min(Y) - fy(.3)) if dn else (max(Y) + fy(.3)), RL[r], 9.8, ha="center", zorder=8)).set_path_effects(halo(s, .2))
    arrow(ax, s, fx, fy); return fig
# final third entries
def ent(d): return d[d.type.isin(["PASS", "DRIBBLE"]) & d.ok & d.x2.notna() & (d.x < 17.5) & (d.x2 >= 17.5) & d.phase.isin(["IN_POSSESSION", "ATTACKING_TRANSITION", "SECOND_BALL"])]
def entries(s):
    w, h = 10.2, 6.5; fig, ax, fx, fy = hd(s, w, h, "Imitatio  |  Dominance", "How both teams reach the final third", "The most common routes of passes and dribbles into the final third. Thicker arrow = used more often.", "Percentages = share of entries on the left, in the centre and on the right.", F2, 51); T = ax.transAxes
    for L, d, n, c in ((.55, HV, NMT[0], s.CORAL), (5.25, NV, NMT[1], second(s))):
        px, py = pitch(ax, s, fx, fy, L, 1.25, 4.4, {}, None, 1); e = ent(d); m = d.match.nunique(); km = KMeans(12, n_init=10, random_state=1).fit(e[["x", "y", "x2", "y2"]]); q = pd.Series(km.labels_).value_counts() / len(e)
        ax.add_patch(Rectangle((px(70), py(0)), px(105) - px(70), py(68) - py(0), transform=T, lw=0, color=mix(s.CANVAS, s.INK, .08), zorder=1))
        for i, v in q.items(): x, y, a, b = km.cluster_centers_[i]; ax.annotate("", (px(a + 52.5), py(b + 34)), (px(x + 52.5), py(y + 34)), xycoords=T, textcoords=T, arrowprops=dict(arrowstyle="-|>", color=mix(s.CANVAS, c, .45 + .55 * v / q.max()), lw=1 + 5 * v / q.max(), mutation_scale=9 + 11 * v / q.max(), shrinkA=0, shrinkB=0), zorder=5)
        ln = np.where(e.y2 > 11.33, 0, np.where(e.y2 < -11.33, 2, 1)); [bold(tx(ax, s, px(97), py(y), f"{100 * (ln == i).mean():.0f}%", 11.5, ha="center", zorder=8), s).set_path_effects(halo(s, .5)) for i, y in enumerate((60, 34, 8))]
        bold(tx(ax, s, fx(L), fy(4.4), n, 12), s); tx(ax, s, fx(L + 4.4), fy(4.4), f"{len(e) / m:.0f} per match", 10.5, s.MUTED, ha="right"); PRT.append((n, len(e) / m, [round(100 * (ln == i).mean()) for i in range(3)], round(100 * (e.type == "DRIBBLE").mean())))
    return fig
PRT = []
# shot maps
def half(ax, s, fx, fy, L, B, W):
    k = W / 68; T = ax.transAxes; X = lambda y: fx(L + (34 - y) * k); Y = lambda x: fy(B + (x - 10) * k); kw = dict(color=s.INK, lw=1, alpha=.55, transform=T, zorder=3)
    for xs, ys in (([-34, 34, 34, -34, -34], [10, 10, 52.5, 52.5, 10]), ([-20.16, -20.16, 20.16, 20.16], [52.5, 36, 36, 52.5]), ([-9.16, -9.16, 9.16, 9.16], [52.5, 47, 47, 52.5])): ax.plot([X(v) for v in xs], [Y(v) for v in ys], **kw)
    ax.plot([X(-3.66), X(3.66)], [Y(52.5) + fy(.05)] * 2, color=s.INK, lw=3.5, transform=T, zorder=3); th = np.linspace(np.pi + .925, 2 * np.pi - .925, 40); ax.plot([X(9.15 * np.cos(t)) for t in th], [Y(41.5 + 9.15 * np.sin(t)) for t in th], **kw); return X, Y
def shots(s):
    w, h = 10.2, 7.3; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Creating and finishing", "Shot maps of both teams", "All league shots, penalties included. Bigger dot = higher xG.", "Hannover: 34 matches. NEC: 17 matches.", F2 + XC, 51); legend(s, ax, fx, fy, h - 2.05, [("Goal", s.CORAL), ("No goal", mix(s.CANVAS, s.INK, .45))]); T = ax.transAxes
    for L, k, n in ((.55, HN_, NMT[0]), (5.25, NE_, NMT[1])):
        d = XS[(XS.league == k[0]) & (XS.season == k[1]) & (XS.squad_id == k[2])]; X, Y = half(ax, s, fx, fy, L, 1.55, 4.4); v = d[d.x > 10].sort_values("xg", ascending=False); m = d.match_id.nunique()
        for g, c, z, al in ((0, mix(s.CANVAS, s.INK, .45), 4, .55), (1, s.CORAL, 6, .92)): q = v[v.goal == g]; ax.scatter([X(a) for a in q.y], [Y(a) for a in q.x], s=14 + 330 * q.xg, color=c, alpha=al, edgecolors=s.CANVAS, lw=.6, transform=T, zorder=z)
        ib = 100 * ((d.x >= 36) & (d.y.abs() <= 20.16)).mean(); bold(tx(ax, s, fx(L), fy(4.62), n, 12), s); tx(ax, s, fx(L), fy(1.25), f"{len(d) / m:.1f} shots per match  |  {ib:.0f}% inside the box  |  {d.xg.mean():.2f} xG per shot", 10); PRT.append((n, len(d) / m, ib, d.xg.mean(), d.xg.sum() / m, int(d.goal.sum())))
    return fig
# switches and goal kicks, 17 matches each
def two(s, eye, title, l1, l2, dr, h=6.9):
    w = 10.2; fig, ax, fx, fy = hd(s, w, h, eye, title, l1, l2, F2, 34)
    for L, d, n in ((.55, H17, NMT[0]), (5.25, NV, NMT[1])): px, py = pitch(ax, s, fx, fy, L, 1.25, 4.4, {}, None, 1); t = dr(ax, s, d, px, py, n); bold(tx(ax, s, fx(L), fy(4.4), n, 12), s); tx(ax, s, fx(L + 4.4), fy(4.4), t, 10.5, s.MUTED, ha="right"); PRT.append((title, n, t))
    return fig, ax, fx, fy
def _sw(ax, s, d, px, py, n):
    q = d[(d.type == "PASS") & d.ok & d.y2.notna() & ((d.y2 - d.y).abs() >= 30)]; c = s.CORAL if "Titz" in n else second(s)
    for r in q.itertuples(): ax.plot([px(r.x + 52.5), px(r.x2 + 52.5)], [py(r.y + 34), py(r.y2 + 34)], color=c, lw=1.1, alpha=.32 if "Titz" in n else .5, transform=ax.transAxes, zorder=3); 
    ax.plot([px(v + 52.5) for v in q.x2], [py(v + 34) for v in q.y2], "o", ms=3.2, color=c, alpha=.9, transform=ax.transAxes, zorder=5); return f"{len(q) / 17:.1f} per match"
switches = lambda s: two(s, "Innovatio  |  Switches instead of crosses", "Switches of play on the pitch", "Completed passes that move the ball at least 30 metres across the pitch. Dot = where the pass ends.", "17 matches per team: Hannover's last 17 of the season, NEC's first 17.", _sw, 6.4)[0]
def _gk(ax, s, d, px, py, n):
    q = d[(d.type == "GOAL_KICK") & d.x2.notna()]; sh = q.x2 < -21
    for r, k in zip(q.itertuples(), sh): c = s.CORAL if k else second(s); ax.plot([px(r.x + 52.5), px(r.x2 + 52.5)], [py(r.y + 34), py(r.y2 + 34)], color=c, lw=.9, alpha=.35, transform=ax.transAxes, zorder=3); ax.plot([px(r.x2 + 52.5)], [py(r.y2 + 34)], "o", ms=4.5, color=c, mec=s.CANVAS, mew=.4, alpha=.95, transform=ax.transAxes, zorder=5)
    return f"{100 * sh.mean():.0f}% short"
def gkicks(s):
    fig, ax, fx, fy = two(s, "Innovatio  |  Building from the back", "Where the goal kicks end", "Goal kicks per team in 17 matches: Hannover's last 17 of the season, NEC's first 17.", "Short = ends within about 30 metres of the own goal line.", _gk); legend(s, ax, fx, fy, 6.9 - 2.05, [("Short goal kick", s.CORAL), ("Long goal kick", second(s))]); return fig
JM = [("nec_pass_network", network(NV, EYE, "NEC's pass network", "Eredivisie 2026/27")), ("nec_pressures", press), ("average_positions", avgpos), ("final_third_entries", entries), ("shot_maps", shots), ("switches_map", switches), ("goal_kicks_map", gkicks), ("hannover_pass_network", network(HV, "Innovatio  |  Building from the back", "Hannover's pass network under Titz", "2. Bundesliga 2025/26"))]
if __name__ == "__main__":
    for n, f in [j for j in JM if not os.environ.get("ONLY") or j[0] in os.environ["ONLY"].split(",")]: render_all(f, "map_" + n, sys.argv[1], themes=sys.argv[2:], dpi=200)
    print(PRT); print("press high", HI.rank(ascending=False)[814], round(HI[814], 1)); [print(n, net(d)[0].round(1).to_string(), net(d)[1].sort_values(ascending=False).head(8).round(1).to_dict()) for n, d in (("HAN", HV), ("NEC", NV))]; sys.stdout.flush(); os._exit(0)
