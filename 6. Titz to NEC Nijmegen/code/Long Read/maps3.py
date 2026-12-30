"""Third set of visuals (17). python maps3.py <out> <Theme> ...   ONLY= for a subset."""
from maps2 import *
import maps2 as m2
DVS = [("Magdeburg 2022/23", ("2. Bundesliga", "22-23", 452)), ("Magdeburg 2023/24", ("2. Bundesliga", "23-24", 452)), ("Magdeburg 2024/25", ("2. Bundesliga", "24-25", 452)), ("Hannover 2025/26", HN_)]
sel = lambda D, k, c="squad_id": D[(D.league == k[0]) & (D.season == k[1]) & (D[c] == k[2])]
B4 = "2. Bundesliga 2022/23 to 2025/26"; OUTX = []
inb = lambda x, y: (x >= 36) & (y.abs() <= 20.16)
def shotdots(ax, s, X, Y, d, ms=1.0):
    v = d[d.x > 10].sort_values("xg", ascending=False)
    for g, c, z, al in ((0, mix(s.CANVAS, s.INK, .45), 4, .5), (1, s.CORAL, 6, .92)): q = v[v.goal == g]; ax.scatter([X(a) for a in q.y], [Y(a) for a in q.x], s=(10 + 240 * q.xg) * ms, color=c, alpha=al, edgecolors=s.CANVAS, lw=.5, transform=ax.transAxes, zorder=z)
# --- 2.1
MIN = lambda d: np.where(d.period == 1, np.minimum(d.t / 60, 44.99), np.minimum(45 + (d.t - 10000) / 60, 89.99))
_g = EV[(EV.type == "SHOT") & EV.ok & (EV.league == "Eredivisie")]; _g = _g[_g.match.isin(pd.concat([NP, NV]).match)]; _g = _g.assign(q=(MIN(_g) // 15).astype(int), us=_g.squadId == 814); QT = _g.groupby(["season", "us", "q"]).size().unstack(fill_value=0)
def quarters(s):
    w, h = 10.2, 7.2; fig, ax, fx, fy = hd(s, w, h, EYE, "When NEC score and concede", "League goals per 15 minutes, own goals not included. Stoppage time counts with the last block of each half.", "Up = scored, down = conceded.", BOTH, 51); c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("Scored", s.CORAL), ("Conceded", c2)]); T = ax.transAxes; k = 1.3 / QT.values.max()
    for L, q, n in ((.55, "25-26", "NEC 2025/26 (34 matches)"), (5.25, "26-27", "NEC 2026/27 (17 matches)")):
        mid = 2.9; bold(tx(ax, s, fx(L), fy(4.78), n, 12), s)
        for i in range(6):
            x = L + i * .735
            for us, c, sg_ in ((True, s.CORAL, 1), (False, c2, -1)):
                v = QT.loc[(q, us)].get(i, 0); H_ = v * k; y0 = mid + .16 if sg_ > 0 else mid - .16 - H_; ax.add_patch(Rectangle((fx(x), fy(y0)), fx(.64), fy(H_), transform=T, lw=0, color=c)); tx(ax, s, fx(x + .32), fy(y0 + H_ + .14 if sg_ > 0 else y0 - .14), str(v), 10.5, ha="center")
            tx(ax, s, fx(x + .32), fy(mid), ["1-15", "16-30", "31-45", "46-60", "61-75", "76-90"][i], 9, s.MUTED2, ha="center")
    return fig
_x3 = sel(XS, NE_).assign(player=lambda d: d.player_name.replace("Dusan Tadic", "Dušan Tadić")); SCO = _x3.groupby("player").agg(n=("xg", "size"), xg=("xg", "sum"), g=("goal", "sum")).sort_values("xg", ascending=False).head(12)
def scorers(s):
    w, h = 10.2, 3.75 + .46 * len(SCO); fig, ax, fx, fy = hd(s, w, h, EYE, "Who gets NEC's chances?", "Expected goals (xG) and goals per player, league matches in 2026/27, penalties included.", "Top 12 by xG. Number of shots in brackets.", "Eredivisie 2026/27" + XC, 17); c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("xG", c2), ("Goals", s.CORAL)]); T = ax.transAxes; mx = 6.2
    for i, (n, r) in enumerate(SCO.iterrows()):
        y = h - 2.65 - i * .46; X = lambda v: fx(3.3 + 5.0 * v / mx); tx(ax, s, fx(.55), fy(y), f"{n} ({r.n:.0f})", 11); ax.plot([X(0), X(mx)], [fy(y)] * 2, color=s.HAIR, lw=.8, transform=T); ax.plot([X(r.xg), X(r.g)], [fy(y)] * 2, color=mix(s.CANVAS, s.INK, .5), lw=3, transform=T, zorder=3); ax.plot([X(r.xg)], [fy(y)], "o", ms=11, color=c2, mec=s.CANVAS, transform=T, zorder=5); ax.plot([X(r.g)], [fy(y)], "o", ms=11, color=s.CORAL, mec=s.CANVAS, transform=T, zorder=6); tx(ax, s, fx(9.65), fy(y), f"{r.xg:.1f} xG, {r.g:.0f} goal{'s' if r.g != 1 else ''}", 10.5, ha="right")
    return fig
# --- 2.2 rolling xG, all matches under Titz
tm = XS.groupby(["league", "season", "match_id", "squad_id"]).xg.sum().rename("f").reset_index(); tot = tm.groupby("match_id").f.transform("sum"); tm["a"] = tot - tm.f
_tz = pd.concat([DT[(DT.Team == t) & (DT.season == q)].sort_values("date").assign(sid=k[2]) for (t, q), (_, k) in zip(S5[:4], DVS)]); RZ = _tz[["season", "match", "sid"]].merge(tm.drop(columns="season"), left_on=["match", "sid"], right_on=["match_id", "squad_id"], how="left").reset_index(drop=True)
for c in "fa": RZ["r" + c] = RZ[c].rolling(10).mean()
def titztrend(s):
    w, h = 10.2, 8.2; fig, ax, fx, fy = hd(s, w, h, "Who is Christian Titz?", "The chances of Titz's teams over 136 matches", "Expected goals (xG) for and against, average of the last ten league matches.", "Dashed lines = start of a new season. The first matches of a season include matches from the one before.", B4 + XC, 136); c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("xG created", s.CORAL), ("xG allowed", c2)]); a = axes(fig, s, w, h, 2.5, "League match under Titz", "xG per match"); d = RZ.dropna(subset=["rf"]); x = d.index + 1
    a.fill_between(x, d.rf, d.ra, where=d.rf >= d.ra, interpolate=True, color=s.CORAL, alpha=.18, lw=0); a.fill_between(x, d.rf, d.ra, where=d.rf < d.ra, interpolate=True, color=c2, alpha=.25, lw=0); a.plot(x, d.rf, color=s.CORAL, lw=2.8); a.plot(x, d.ra, color=c2, lw=2.8); a.set_xlim(1, 138); a.set_ylim(.5, 3.05)
    for i, (n, _) in enumerate(DVS): i and a.axvline(34 * i + .5, color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); a.text(34 * i + 17, 2.93, n, ha="center", va="center", fontsize=10.3, color=s.INK, family=s.SANS)
    fin(a, s); return fig
# --- 2.3 quads
def _hs(D, key):
    def dr(fig, ax, s, it, fx, fy, L, B0, w, h):
        d = sel(D, it[1], key); W = 4.4; k = W / 68; T = ax.transAxes; X = lambda y: fx(L + (34 - y) * k); Y = lambda x: fy(B0 + (x - 13) * k * 1.0); kw = dict(color=s.INK, lw=1, alpha=.55, transform=T, zorder=3)
        for xs, ys in (([-34, 34, 34, -34, -34], [13, 13, 52.5, 52.5, 13]), ([-20.16, -20.16, 20.16, 20.16], [52.5, 36, 36, 52.5]), ([-9.16, -9.16, 9.16, 9.16], [52.5, 47, 47, 52.5])): ax.plot([X(v) for v in xs], [Y(v) for v in ys], **kw)
        ax.plot([X(-3.66), X(3.66)], [Y(52.5) + fy(.04)] * 2, color=s.INK, lw=3, transform=T, zorder=3); shotdots(ax, s, X, Y, d[d.x > 13], .75); m = d.match_id.nunique(); OUTX.append((key, it[0], round(len(d) / m, 1), round(100 * inb(d.x, d.y).mean()), round(d.xg.mean(), 3), round(d.xg.sum() / m, 2), int(d.goal.sum()))); return f"{len(d) / m:.1f} shots, {100 * inb(d.x, d.y).mean():.0f}% in the box"
    return dr
def quad2(s, eye, title, l1, l2, items, dr, ft, nm_, leg=None, h=10.4):
    w = 10.2; fig, ax, fx, fy = hd(s, w, h, eye, title, l1, l2, ft, nm_); leg and legend(s, ax, fx, fy, h - 2.05, leg)
    for i, it in enumerate(items): L, B0 = (.55, 5.25)[i % 2], (4.62, 1.05)[i // 2]; t = dr(fig, ax, s, it, fx, fy, L, B0, w, h); bold(tx(ax, s, fx(L), fy(B0 + 3.08), it[0], 12), s); tx(ax, s, fx(L + 4.4), fy(B0 + 3.08), t, 10, s.MUTED, ha="right")
    return fig
GLG = lambda s, g: [(g, s.CORAL), ("No goal", mix(s.CANVAS, s.INK, .45))]
tshots = lambda s: quad2(s, "Titz over the years", "Four seasons of shots under Titz", "All league shots by Titz's teams, penalties included. Bigger dot = higher xG.", "Averages per match, 34 matches per season.", DVS, _hs(XS, "squad_id"), B4 + XC, 136, GLG(s, "Goal"))
tconc = lambda s: quad2(s, "Titz over the years", "Four seasons of shots against Titz's teams", "All league shots by opponents, penalties included. Bigger dot = higher xG.", "Averages per match, 34 matches per season.", DVS, _hs(S_, "opp"), B4 + XC, 136, GLG(s, "Goal conceded"))
def _dz(fig, ax, s, it, fx, fy, L, B0, w, h):
    l = DP.loc[it[1][:2]]; v = l.loc[it[1][2]] - l.drop(it[1][2]).mean(); pitch(ax, s, fx, fy, L, B0, 4.4, v, sg, 1.8, 8.5); hi = l.loc[[4, 5], :].sum() if False else l.loc[:, [c for c in l.columns if c[0] >= 3]].sum(axis=1); OUTX.append(("def opp half", it[0], round(hi[it[1][2]], 1), "avg", round(hi.drop(it[1][2]).mean(), 1), "rank", int(hi.rank(ascending=False)[it[1][2]]))); return f"{hi[it[1][2]]:.0f}% in the opponent's half"
tdef = lambda s: quad2(s, "Titz over the years", "Where Titz's teams defend", "Share of defensive actions per zone, compared with the average team in the same season.", "Difference in percentage points. All teams play from left to right.", DVS, _dz, B4, 136, [("More than average", s.CORAL), ("Less than average", second(s))])
# --- Imitatio
BOXE = lambda d: d[d.type.isin(["PASS", "DRIBBLE"]) & d.ok & d.x2.notna() & ~inb(d.x, d.y) & inb(d.x2, d.y2) & d.phase.isin(["IN_POSSESSION", "ATTACKING_TRANSITION", "SECOND_BALL"])]
def _bx(ax, s, d, px, py, n):
    q = BOXE(d); cr = q.action.isin(["HIGH_CROSS", "LOW_CROSS"]); dr = q.type == "DRIBBLE"; T = ax.transAxes
    for m, c, z in ((~cr & ~dr, mix(s.CANVAS, s.INK, .6), 3), (cr, second(s), 4), (dr, s.CORAL, 5)):
        for r in q[m].itertuples(): ax.plot([px(r.x + 52.5), px(r.x2 + 52.5)], [py(r.y + 34), py(r.y2 + 34)], color=c, lw=1, alpha=.55, transform=T, zorder=z)
        ax.plot([px(v + 52.5) for v in q.x2[m]], [py(v + 34) for v in q.y2[m]], "o", ms=3, color=c, transform=T, zorder=z + 2, alpha=.9)
    OUTX.append(("box", n, len(q) / 17, "cross", round(cr.mean() * 100), "dribble", round(dr.mean() * 100), "pass", round((~cr & ~dr).mean() * 100))); return f"{len(q) / 17:.1f} per match"
def boxent(s): fig, ax, fx, fy = two(s, "Imitatio  |  Dominance", "How both teams get into the box", "Completed passes, crosses and dribbles from outside to inside the box, without set pieces. Dot = end point.", "17 matches per team: Hannover's last 17 of the season, NEC's first 17.", _bx); legend(s, ax, fx, fy, 6.9 - 2.05, [("Pass", mix(s.CANVAS, s.INK, .6)), ("Cross", second(s)), ("Dribble", s.CORAL)]); return fig
wbs = lambda s: quad(s, "Imitatio  |  The back three", "Where the wing-backs touch the ball", "Touches as a wing-back in league matches. Brighter = more touches. All teams play from left to right.", "Percentages = share of touches in the final third.", [("Neubauer, Hannover (left)", "Maurice Neubauer", "25-26", 1, "LEFT_WINGBACK_DEFENDER"), ("Bischoff, NEC (left)", "Clement Bischoff", "26-27", 0, "LEFT_WINGBACK_DEFENDER"), ("Matsuda, Hannover (right)", "Hayate Matsuda", "25-26", 1, "RIGHT_WINGBACK_DEFENDER"), ("Tahaui, NEC (right)", "Adam Tahaui", "26-27", 0, "RIGHT_WINGBACK_DEFENDER")], _hw, F2, 51)
def _hw(fig, ax, s, it, fx, fy, L, B0, w, h, stat="ft"):
    d = EV[(EV.player == it[1]) & (EV.season == it[2]) & EV.type.isin(["PASS", "RECEPTION", "DRIBBLE", "SHOT"])]; d = d[d.pos.isin(it[4] if isinstance(it[4], tuple) else (it[4],))]; a = fig.add_axes([L / w, B0 / h, 4.4 / w, 4.4 * 68 / 105 / h]); c = s.CORAL if it[3] else second(s)
    a.hexbin(d.x + 52.5, d.y + 34, gridsize=(17, 6), extent=(0, 105, 0, 68), cmap=LC.from_list("t", [mix(s.CANVAS, s.INK, .05), mix(s.CANVAS, c, .55), c, mix(c, "#FFFFFF", .5)]), edgecolors=s.CANVAS, linewidths=1.2, mincnt=0); a.set_xlim(0, 105); a.set_ylim(0, 68); a.axis("off"); a.set_zorder(0); ax.set_zorder(2); ax.patch.set_alpha(0); pitch(ax, s, fx, fy, L, B0, 4.4, {}, None, 1)
    ft, own, op = (100 * v.mean() for v in (d.x > 17.5, d.x < 0, d.x > 0)); OUTX.append((it[0], len(d), d.match.nunique(), "ft", round(ft), "own half", round(own), "own third", round(100 * (d.x < -17.5).mean()), "meanx", round(d.x.mean() + 52.5, 1))); return f"{ft:.0f}% in the final third" if stat == "ft" else f"{own:.0f}% in the own half"
def hpress(s):
    w, h = 10.2, 6.5; fig, ax, fx, fy = hd(s, w, h, "Imitatio  |  Defending high", "Where both teams put pressure on the ball", "Moments in which a player pressed an opponent on the ball. Brighter = more pressures.", "Both teams play from left to right. Colours are scaled per team.", F2, 51); T = ax.transAxes; r_ = PRZ.groupby(["league", "season", "squadId", "hi"]).n.sum().unstack(); r_ = 100 * r_[True] / r_.sum(axis=1)
    for L, k, n, c in ((.55, HN_, NMT[0], s.CORAL), (5.25, NE_, NMT[1], second(s))):
        ms_ = one(k).match.unique(); d = EV[EV.match.isin(ms_) & (EV.squadId != k[2]) & EV.presser.notna()]; a = fig.add_axes([L / w, 1.25 / h, 4.4 / w, 4.4 * 68 / 105 / h]); a.hexbin(-d.x + 52.5, -d.y + 34, gridsize=(17, 6), extent=(0, 105, 0, 68), cmap=LC.from_list("t", [mix(s.CANVAS, s.INK, .05), mix(s.CANVAS, c, .55), c, mix(c, "#FFFFFF", .5)]), edgecolors=s.CANVAS, linewidths=1.2, mincnt=0); a.set_xlim(0, 105); a.set_ylim(0, 68); a.axis("off"); a.set_zorder(0); ax.set_zorder(2); ax.patch.set_alpha(0); pitch(ax, s, fx, fy, L, 1.25, 4.4, {}, None, 1)
        g = r_.loc[k[:2]]; bold(tx(ax, s, fx(L), fy(4.4), n, 12), s); tx(ax, s, fx(L + 4.4), fy(4.4), f"{g[k[2]]:.0f}% in opp. half", 10.3, s.MUTED, ha="right"); OUTX.append(("press", n, round(len(d) / len(ms_), 1), round(g[k[2]], 1), "avg", round(g.drop(k[2]).mean(), 1), "rank", int(g.rank(ascending=False)[k[2]])))
    return fig
# --- Aemulatio
_hm = DT[(DT.Team == NC) & (DT.season == "26-27")]; HID = set(_hm[_hm.home == NC].match)
def homeaway(s):
    items = [("Home, NEC's shots", 1, 1), ("Home, shots conceded", 1, 0), ("Away, NEC's shots", 0, 1), ("Away, shots conceded", 0, 0)]; base = S_[(S_.season == "26-27") & (S_.league == "Eredivisie")]
    def dr(fig, ax, s, it, fx, fy, L, B0, w, h):
        d = base[(base.squad_id == 814) if it[2] else (base.opp == 814)]; d = d[d.match_id.isin(HID) == bool(it[1])].assign(league="q", season="q", squad_id=0); n = d.match_id.nunique(); _hs(d, "squad_id")(fig, ax, s, (it[0], ("q", "q", 0)), fx, fy, L, B0, w, h); return f"{len(d) / n:.1f} shots, {d.xg.sum() / n:.2f} xG per match"
    return quad2(s, "Aemulatio  |  Winning at home", "NEC's shots at home and away", "All league shots in 2026/27, penalties included. Bigger dot = higher xG.", "Nine home matches and eight away matches.", items, dr, "Eredivisie 2026/27" + XC, 17, GLG(s, "Goal"))
def _tr(ax, s, d, px, py, n):
    k = HN_ if "Titz" in n else NE_; q = TR[TR.match.isin(d.match.unique()) & (TR.squadId == k[2])]
    for m, c, z, ms in ((~q.goal, second(s), 5, 5.5), (q.goal, s.CORAL, 6, 9)): ax.plot([px(v + 52.5) for v in q.x[m]], [py(v + 34) for v in q.y[m]], "o", ms=ms, color=c, mec=s.CANVAS, mew=.7, alpha=.95, transform=ax.transAxes, zorder=z)
    OUTX.append(("trans", n, len(q), int(q.goal.sum()), "opp half%", round(100 * (q.x > 0).mean()), "final third%", round(100 * (q.x > 17.5).mean()), "own third%", round(100 * (q.x < -17.5).mean()))); return f"{len(q)} shots, {int(q.goal.sum())} goals"
def tr2(s): fig, ax, fx, fy = two(s, "Aemulatio  |  Defending transitions", "Where both teams lose the ball before a shot", "Each dot = the place where the opponent won the ball before a shot from a transition.", "17 matches per team: Hannover's last 17 of the season, NEC's first 17.", _tr); legend(s, ax, fx, fy, 6.9 - 2.05, [("Goal conceded", s.CORAL), ("Shot conceded", second(s))]); return fig
# passes before a shot
_e = EV.reset_index(drop=True); _pi = _e.index[_e.type == "SHOT"]
def kp(d):
    d = d.sort_index(); out = []; ix = d.index.to_numpy(); pos = {i: n for n, i in enumerate(ix)}
    for i in d.index[(d.type == "SHOT")]:
        n = pos[i]
        for j in range(n - 1, max(n - 6, -1), -1):
            r = d.loc[ix[j]]
            if r.match != d.at[i, "match"] or r.seq != d.at[i, "seq"] or r.type == "SHOT": break
            if r.type in ("PASS", "CORNER", "FREE_KICK", "THROW_IN"):
                if r.type == "PASS" and r.ok and r.rec == d.at[i, "pid"] and pd.notna(r.x2): out.append((r.player, r.x, r.y, r.x2, r.y2, r.action, d.at[i, "ok"]))
                break
    return pd.DataFrame(out, columns="player x y x2 y2 action goal".split())
def _kp(ax, s, d, px, py, n):
    q = kp(d); T = ax.transAxes
    for g, c, z in ((False, mix(s.CANVAS, s.INK, .5), 3), (True, s.CORAL, 5)):
        for r in q[q.goal == g].itertuples(): ax.annotate("", (px(r.x2 + 52.5), py(r.y2 + 34)), (px(r.x + 52.5), py(r.y + 34)), xycoords=T, textcoords=T, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.5 if g else .8, alpha=.95 if g else .6, mutation_scale=8 if g else 6, shrinkA=0, shrinkB=0), zorder=z)
    w_ = q.y.abs() > 20.16; OUTX.append(("keypass", n, len(q), round(len(q) / 17, 1), "wide%", round(100 * w_.mean()), "cross%", round(100 * q.action.isin(["HIGH_CROSS", "LOW_CROSS"]).mean()), "goals", int(q.goal.sum()), q.player.value_counts().head(4).to_dict())); return f"{len(q) / 17:.1f} per match"
def kpass(s): fig, ax, fx, fy = two(s, "Aemulatio  |  Creating and finishing", "The last pass before the shot", "Completed passes (no corners, free kicks or throw-ins) followed by a shot of the receiver. Arrow = direction of the pass.", "17 matches per team: Hannover's last 17 of the season, NEC's first 17.", _kp); legend(s, ax, fx, fy, 6.9 - 2.05, [("Led to a goal", s.CORAL), ("Led to a shot", mix(s.CANVAS, s.INK, .5))]); return fig
HC = HV[(HV.type == "CORNER") & HV.x2.notna()].copy(); _s2 = HV[HV.type == "SHOT"]; HC["shot"] = [((_s2.match == r.match) & (_s2.period == r.period) & (_s2.t > r.t) & (_s2.t <= r.t + 10)).any() for r in HC.itertuples()]
def hcorn(s):
    w, h = 10.2, 7.3; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Set pieces", "Where Hannover's corners landed under Titz", "All Hannover corners in 2025/26. Dot = where the first ball ends.", "Coral = Hannover had a shot within 10 seconds.", "2. Bundesliga 2025/26", 34); legend(s, ax, fx, fy, h - 2.05, [("Shot", s.CORAL), ("No shot", mix(s.CANVAS, s.INK, .45))]); T = ax.transAxes
    for L, d, n in ((.55, HC[HC.y > 0], "From the left"), (5.25, HC[HC.y < 0], "From the right")):
        X, Y = half(ax, s, fx, fy, L, 1.55, 4.4)
        for g, c, z, m in ((False, mix(s.CANVAS, s.INK, .45), 4, 5), (True, s.CORAL, 6, 7)): v = d[(d.shot == g) & (d.x2 > 10)]; ax.plot([X(a) for a in v.y2], [Y(a) for a in v.x2], "o", ms=m, color=c, alpha=.85, mec=s.CANVAS, mew=.6, transform=T, zorder=z)
        bold(tx(ax, s, fx(L), fy(4.62), n, 12), s); tx(ax, s, fx(L), fy(1.25), f"{len(d)} corners  |  {100 * d.shot.mean():.0f}% led to a shot", 10); OUTX.append(("Hcorner", n, len(d), round(d.shot.mean(), 3), d.player.value_counts().head(3).to_dict()))
    return fig
# --- Innovatio
def gkout(k, short=None):
    d = one(k).match.unique(); D = EV[EV.match.isin(d)]; res = []
    for i in D.index[(D.type == "GOAL_KICK") & (D.squadId == k[2]) & D.x2.notna()]:
        r = D.loc[i]; q = D.loc[i + 1:i + 60]; q = q[(q.match == r.match) & (q.period == r.period) & (q.t <= r.t + 20)]; o = q[(q.squadId == k[2]) & q.type.isin(["PASS", "RECEPTION", "DRIBBLE", "SHOT", "THROW_IN", "FREE_KICK"])]
        mx = max(o.x.max() if len(o) else -52, r.x2 if False else -52); res.append((r.x2 < -21, mx > 0, mx > 17.5, (o.type == "SHOT").any(), ((q.squadId != k[2]) & (q.type == "SHOT")).any()))
    return pd.DataFrame(res, columns="short half third shot against".split())
GO = {k: gkout(k) for k in (HN_, NE_)}
def gkafter(s):
    w, h = 10.2, 7.0; fig, ax, fx, fy = hd(s, w, h, "Innovatio  |  Building from the back", "What happens after a goal kick", "Share of goal kicks after which the team had the ball in the opponent's half or the final third within 20 seconds.", "Short = ends within about 30 metres of the own goal line. Number of goal kicks in brackets.", F2, 51); legend(s, ax, fx, fy, h - 2.05, [(NMT[0], s.CORAL), (NMT[1], second(s))]); T = ax.transAxes; y = h - 2.75
    for sh, sn in ((True, "Short goal kicks"), (False, "Long goal kicks")):
        bold(tx(ax, s, fx(.55), fy(y), sn, 12), s); y -= .42
        for col, cn in (("half", "Ball in the opponent's half"), ("third", "Ball in the final third")):
            tx(ax, s, fx(.55), fy(y - .14), cn, 11)
            for dy, k, c in ((0, HN_, s.CORAL), (-.28, NE_, second(s))): q = GO[k][GO[k].short == sh]; v = 100 * q[col].mean(); ax.add_patch(Rectangle((fx(3.55), fy(y + dy - .115)), fx(5.0 * v / 100), fy(.23), transform=T, lw=0, color=c)); tx(ax, s, fx(3.65 + 5.0 * v / 100), fy(y + dy), f"{v:.0f}%  ({len(q)})", 10); OUTX.append(("gk", sn, cn, k[2], round(v, 1), len(q), "shot", round(100 * q.shot.mean(), 1), "against", round(100 * q.against.mean(), 1)))
            y -= .72
        y -= .12
    return fig
YM = 10
def sonar(s):
    w, h = 10.2, 7.9; fig, ax, fx, fy = hd(s, w, h, "Innovatio  |  Building from the back", "In which direction do both teams pass?", "Completed passes in settled possession, per direction. Longer = larger share of the team's passes.", "Up = towards the opponent's goal. Percentages = share of passes forward, sideways and back.", F2, 51)
    for L, d, n, c in ((.55, HV, NMT[0], s.CORAL), (5.25, NV, NMT[1], second(s))):
        q = d[(d.type == "PASS") & d.ok & d.x2.notna() & (d.phase == "IN_POSSESSION")]; th = np.arctan2(q.y2 - q.y, q.x2 - q.x); nb = 16; b = (np.round(th / (2 * np.pi / nb)).astype(int)) % nb; sh = np.bincount(b, minlength=nb) / len(q); a = fig.add_axes([(L + .3) / w, 1.55 / h, 3.8 / w, 3.8 / h], projection="polar"); a.set_facecolor(s.CANVAS); a.set_theta_zero_location("N"); a.bar(np.arange(nb) * 2 * np.pi / nb, 100 * sh, width=2 * np.pi / nb * .9, color=c, edgecolor=s.CANVAS, lw=1.2, zorder=3); a.set_ylim(0, YM); a.set_yticks([5, 10]); a.set_yticklabels(["5%", "10%"], fontsize=8, color=s.MUTED2, family=s.SANS); a.set_rlabel_position(168); a.set_xticks([]); a.grid(color=s.HAIR, lw=.8); a.spines["polar"].set_color(s.HAIR)
        g = np.degrees(np.abs(th)); f, sd, bk = 100 * (g <= 45).mean(), 100 * ((g > 45) & (g < 135)).mean(), 100 * (g >= 135).mean(); bold(tx(ax, s, fx(L), fy(5.75), n, 12), s); tx(ax, s, fx(L + 2.2), fy(1.25), f"{f:.0f}% forward  |  {sd:.0f}% sideways  |  {bk:.0f}% back", 10.5, ha="center"); OUTX.append(("sonar", n, round(f, 1), round(sd, 1), round(bk, 1), "max", round(100 * sh.max(), 1), "median len", round(np.hypot(q.x2 - q.x, q.y2 - q.y).median(), 1), "passes pm", round(len(q) / d.match.nunique())))
    return fig
def _ca(ax, s, d, px, py, n):
    q = d[(d.type == "DRIBBLE") & d.ok & d.x2.notna()]; q = q[(np.hypot(52.5 - q.x, q.y) - np.hypot(52.5 - q.x2, q.y2)) >= 10]; c = s.CORAL if "Titz" in n else second(s)
    for r in q.itertuples(): ax.plot([px(r.x + 52.5), px(r.x2 + 52.5)], [py(r.y + 34), py(r.y2 + 34)], color=c, lw=1.1, alpha=.4, transform=ax.transAxes, zorder=3)
    ax.plot([px(v + 52.5) for v in q.x2], [py(v + 34) for v in q.y2], "o", ms=2.8, color=c, alpha=.9, transform=ax.transAxes, zorder=5); OUTX.append(("carry", n, len(q), round(len(q) / 17, 1), "start own half%", round(100 * (q.x < 0).mean()), q.player.value_counts().head(5).to_dict())); return f"{len(q) / 17:.1f} per match"
carries = lambda s: two(s, "Innovatio  |  Building from the back", "Bringing the ball forward with the feet", "Dribbles that bring the ball at least 10 metres closer to the opponent's goal. Dot = where the dribble ends.", "17 matches per team: Hannover's last 17 of the season, NEC's first 17.", _ca, 6.4)[0]
MF = ("DEFENSE_MIDFIELD", "CENTRAL_MIDFIELD")
mids = lambda s: quad(s, "Innovatio  |  The players", "Where the midfielders touch the ball", "Touches as a central or defensive midfielder. Brighter = more touches. All teams play from left to right.", "Percentages = share of touches in the own half.", [("Leopold, Hannover 2025/26", "Enzo Leopold", "25-26", 1, MF), ("Aseko, Hannover 2025/26", "Noel Aseko", "25-26", 1, MF), ("Nejašmić, NEC 2026/27", "Darko Nejašmić", "26-27", 0, MF), ("Lebreton, NEC 2026/27", "Noé Lebreton", "26-27", 0, MF)], lambda *a: _hw(*a, stat="own"), F2, 51)
J3 = [("goals_per_15", quarters), ("nec_scorers", scorers), ("titz_xg_trend", titztrend), ("titz_shots", tshots), ("titz_shots_conceded", tconc), ("titz_defending", tdef), ("box_entries", boxent), ("wingbacks", wbs), ("pressures_both", hpress), ("nec_home_away_shots", homeaway), ("transitions_both", tr2), ("last_pass", kpass), ("hannover_corners", hcorn), ("goal_kick_after", gkafter), ("pass_directions", sonar), ("carries", carries), ("midfielders", mids)]
if __name__ == "__main__":
    for n, f in [j for j in J3 if not os.environ.get("ONLY") or j[0] in os.environ["ONLY"].split(",")]:
        try: render_all(f, "map_" + n, sys.argv[1], themes=sys.argv[2:], dpi=200)
        except Exception as e: import traceback; print("FAIL", n); traceback.print_exc()
    for o in OUTX: print(o)
    if not os.environ.get("ONLY"):
        print(QT); print(SCO); d = RZ; print(d.f.isna().sum(), d.groupby("season")[["f", "a"]].mean()); print(d[["rf", "ra"]].iloc[9::6].round(2).T.to_string()); r = d.rf - d.ra; print("best", r.idxmax() + 1, r.max(), d.loc[r.idxmax(), ["rf", "ra"]].tolist(), "worst", r.idxmin() + 1, r.min(), d.loc[r.idxmin(), ["rf", "ra"]].tolist()); print("created more in", {q: int((g.rf > g.ra).sum()) for q, g in d.groupby("season")}, "single matches", {q: int((g.f > g.a).sum()) for q, g in d.groupby("season")})
    try:
        print('NEC corners', len(CK), CK.shot.mean(), CK.columns.tolist())
    except Exception as e: print('CK', e)
    sys.stdout.flush(); os._exit(0)
