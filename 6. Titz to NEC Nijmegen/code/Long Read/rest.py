"""Visuals for sections 5 to 16. python rest.py <out root> <Theme> ..."""
from nums import *
from matplotlib.ticker import MultipleLocator
LG = lambda t: E_ if t == NC else B2; IX = [(LG(t), q, t) for t, q in S5]; LAB = [f"{'Magdeburg' if t == MG else 'Hannover' if t == HA_ else 'NEC'} {yr(q)}" for t, q in S5]; TZ = IX[:4]; NX = IX[4:]; ALLQ = "2. Bundesliga 2022/23 to 2025/26, Eredivisie 2025/26 and 2026/27"
KEEP = AL.index[[(l == B2 and q in ("22-23", "23-24", "24-25", "25-26")) or l == E_ for l, q, t in AL.index]]; NM_ = int(SA[SA.set_index(["league", "season", "Team"]).index.isin(KEEP)].match.nunique()); N6 = sum(int(G.n[i]) for i in IX); LEG6 = lambda s: [("Titz's teams", s.CORAL), ("Schreuder's NEC", second(s))]
def bars6(s, eye, title, l1, l2, v, fmt, mx, avg=None, h=6.4):
    w = 10.2; fig, ax, fx, fy = hd(s, w, h, eye, title, l1, l2, ALLQ, N6 if avg is None else NM_); legend(s, ax, fx, fy, h - 2.05, LEG6(s)); T = ax.transAxes; x0, full = 2.75, 6.0
    for i, (n, u) in enumerate(zip(LAB, v)):
        y = h - 2.7 - i * .46 - (.18 if i > 3 else 0); ax.add_patch(Rectangle((fx(x0), fy(y - .16)), fx(full * u / mx), fy(.32), transform=T, lw=0, color=s.CORAL if i < 4 else second(s), zorder=3)); tx(ax, s, fx(.55), fy(y), n, 11); bold(tx(ax, s, fx(9.65), fy(y), fmt.format(u), 11.5, ha="right"), s)
        if avg is not None: ax.plot([fx(x0 + full * avg[i] / mx)] * 2, [fy(y - .21), fy(y + .21)], color=s.INK, lw=2, transform=T, zorder=5)
    return fig
def scat(s, eye, title, l1, l2, x, y, xl, yl, off, xf="{:.0f}", yf="{:.0f}", keep=None, ft=ALLQ, nm=None, yst=None, xr=None):
    w, h = 10.2, 10.2; k = KEEP if keep is None else keep; fig, ax, fx, fy = hd(s, w, h, eye, title, l1, l2, ft, nm or NM_); g = mix(s.CANVAS, s.INK, .36); legend(s, ax, fx, fy, h - 2.05, LEG6(s) + [("Other teams", g)]); a = axes(fig, s, w, h, 2.4, xl, yl); o = [i for i in k if i not in IX]; a.scatter(x[o], y[o], s=62, color=g, edgecolors=s.CANVAS, lw=.8, zorder=3); a.axvline(x[k].mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); a.axhline(y[k].mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7)
    for i, n in zip(IX, LAB):
        a.scatter([x[i]], [y[i]], s=190, color=s.CORAL if i in TZ else second(s), edgecolors=s.CANVAS, lw=1.2, zorder=6); ha, dx, dy = off.get(n, ("left", 12, 0)); a.annotate(n, (x[i], y[i]), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=11, color=s.INK, family=s.SANS, zorder=7).set_path_effects(halo(s))
    a.margins(.07); a.yaxis.set_major_locator(MultipleLocator(yst)) if yst else None; a.set_xlim(right=xr) if xr else None; a.xaxis.set_major_formatter(lambda v, p: xf.format(v)); a.yaxis.set_major_formatter(lambda v, p: yf.format(v)); fin(a, s); return fig
L6 = lambda col, fr=G: [fr.loc[(i[0], i[1])][col].mean() for i in IX]
# 5
DV = [("Defending in the final third", AL["High Press"], "{:.0f}%", (0, 20)), ("Height of defending", AL["Def action height"], "{:.0f} m", (28, 48)), ("Shots allowed from transitions", G.ta, "{:.1f}", (2, 6)), ("Crosses", AL["Crossing"], "{:.0f}", (0, 25)), ("Shots from inside the box", G.boxpct, "{:.0f}%", (40, 80)), ("Playing with a back three", G.b5pct, "{:.0f}%", (0, 110))]
def develop(s):
    w, h = 10.2, 8.8; fig, ax, fx, fy = hd(s, w, h, "Titz over the years", "How Titz's teams have changed", "Averages per 2. Bundesliga season: Magdeburg 2022/23 to 2024/25 and Hannover 96 2025/26.", "Share of defensive actions, shots and time. Dashed line = NEC 2026/27.", ALLQ.replace("2025/26 and ", ""), 136 + 17); legend(s, ax, fx, fy, h - 2.05, [("Titz's teams", s.CORAL), ("NEC 2026/27", second(s))])
    for i, (n, v, f, yl) in enumerate(DV):
        a = fig.add_axes([(.65 + (i % 3) * 3.05) / w, (4.35 - (i // 3) * 3.0) / h, 2.75 / w, 1.75 / h]); a.set_facecolor(s.CANVAS); [p.set_visible(False) for p in a.spines.values()]; u = [v[k] for k in TZ]; a.plot(range(4), u, color=s.CORAL, lw=2.4, zorder=4); a.scatter(range(4), u, s=70, color=s.CORAL, edgecolors=s.CANVAS, zorder=5); a.axhline(v[NX[1]], color=second(s), lw=1.6, ls=(0, (4, 3)), zorder=3); a.set_ylim(*yl); a.set_xlim(-.35, 3.35); a.set_yticks([]); a.set_xticks(range(4)); a.set_xticklabels(["22/23", "23/24", "24/25", "25/26"]); a.tick_params(length=0, labelsize=8.8, colors=s.MUTED2); a.grid(axis="x", color=s.HAIR, lw=.7); fin(a, s); bold(ax.text(fx(.65 + (i % 3) * 3.05), fy(4.35 - (i // 3) * 3.0 + 2.0), n, transform=ax.transAxes, fontsize=11.2, color=s.INK, family=s.SANS, va="center"), s)
        for j in (0, 1, 2, 3): a.annotate(f.format(u[j]), (j, u[j]), xytext=(0, 12 if n != "Shots allowed from transitions" else 12), textcoords="offset points", ha="center", va="center", fontsize=10, color=s.INK, family=s.SANS, zorder=7).set_path_effects(halo(s, .3))
    return fig
# 6, 7
dom = lambda s: scat(s, "Imitatio  |  Dominance", "Possession and field tilt", "Each dot = one team in one season, 2. Bundesliga and Eredivisie.", "Field tilt = share of all final third passes. Dashed lines = average.", AL["Possession"], AL["Field Tilt"], "Possession", "Field tilt", {"Magdeburg 2024/25": ("left", -8, -17), "Hannover 2025/26": ("right", -12, 0)}, "{:.0f}%", "{:.0f}%", xr=68)
b3 = lambda s: bars6(s, "Imitatio  |  The back three", "Playing with a back three", "Share of the time with three centre-backs, including formations with five defenders.", "White line = league average of that season.", [G.b5pct[i] for i in IX], "{:.0f}%", 110, L6("b5pct"))
# 8 defensive maps
DZ_ = pd.read_parquet(H / "def_zones.parquet"); DZ_["share"] = 100 * DZ_.n / DZ_.groupby(["match", "squadId"]).n.transform("sum"); DP = DZ_.pivot_table(index=["league", "season", "squadId", "match"], columns=["zx", "zy"], values="share", fill_value=0).groupby(level=[0, 1, 2]).mean(); sid = lambda t, q: int(SA[(SA.Team == t) & (SA.season == q)].squad_id.iat[0])
def dz(t, q): l = DP.loc[(LG(t), q)]; return l.loc[sid(t, q)] - l.drop(sid(t, q)).mean()
def pitch(ax, s, fx, fy, L, B, W_, vals, lab, mx, fs=9):
    H_ = W_ * 68 / 105; cw, ch, T = W_ / 6, H_ / 5, ax.transAxes; c2 = second(s)
    for (i, j), v in vals.items(): ax.add_patch(Rectangle((fx(L + i * cw), fy(B + j * ch)), fx(cw), fy(ch), transform=T, lw=1.2, edgecolor=s.CANVAS, facecolor=mix(s.CANVAS, s.CORAL if v > 0 else c2, min(.08 + .82 * abs(v) / mx, .9)), zorder=2)); bold(tx(ax, s, fx(L + (i + .5) * cw), fy(B + (j + .5) * ch), lab(v), fs, ha="center", zorder=6), s)
    px, py = lambda x: fx(L + x / 105 * W_), lambda y: fy(B + y / 68 * H_)
    for xs, ys in (([0, 105, 105, 0, 0], [0, 0, 68, 68, 0]), ([52.5, 52.5], [0, 68]), ([0, 16.5, 16.5, 0], [13.84, 13.84, 54.16, 54.16]), ([105, 88.5, 88.5, 105], [13.84, 13.84, 54.16, 54.16])): ax.plot([px(x) for x in xs], [py(y) for y in ys], color=s.INK, lw=1, alpha=.55, transform=T, zorder=4)
    return px, py
sg = lambda v: "0.0" if abs(v) < .05 else f"{v:+.1f}".replace("-", "−")
def defmap(s):
    w, h = 10.2, 6.9; fig, ax, fx, fy = hd(s, w, h, "Imitatio  |  Defending high", "Where both teams defend", "Share of defensive actions per zone, compared with the average team in the same league and season.", "Difference in percentage points. Both teams play from left to right.", "2. Bundesliga 2025/26 and Eredivisie 2026/27", 51); legend(s, ax, fx, fy, h - 2.05, [("More than average", s.CORAL), ("Less than average", second(s))]); a, b = dz(HA_, "25-26"), dz(NC, "26-27"); mx = 1.8
    for L, v, n in ((.55, a, "Titz's Hannover 2025/26"), (5.25, b, "Schreuder's NEC 2026/27")): pitch(ax, s, fx, fy, L, 1.2, 4.4, v, sg, mx); bold(tx(ax, s, fx(L), fy(4.3), n, 12), s)
    return fig
# 10 home
HM = PA[(PA.Team == NC) & (PA.season == "26-27")].sort_values("date"); CN = lambda t: SHORT(t).replace("SC Telstar", "Telstar").replace("Excelsior Rotterdam", "Excelsior").replace("Go Ahead Eagles", "GA Eagles").replace("Sparta Rotterdam", "Sparta").replace("SC Heerenveen", "Heerenveen").replace("Willem II", "Willem II").replace("ADO Den Haag", "ADO").replace("SC Cambuur", "Cambuur").replace("FC ", "").replace("Fortuna Sittard", "Fortuna").replace("PEC Zwolle", "PEC Zwolle")
def home(s):
    w, h = 10.2, 6.6; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Winning at home", "NEC's results at home and away", "NEC's league results in 2026/27, in order of date.", "Score = NEC's goals first.", "Eredivisie 2026/27", 17); g, c2, T = mix(s.CANVAS, s.INK, .3), second(s), ax.transAxes; legend(s, ax, fx, fy, h - 2.05, [("Win", s.CORAL), ("Draw", g), ("Defeat", c2)])
    for y, R_, n in ((2.75, HM[HM.home == NC], "Home"), (1.2, HM[HM.home != NC], "Away")):
        bold(tx(ax, s, fx(.55), fy(y + 1.12), f"{n}: {R_.Points.sum():.0f} points from {len(R_)} matches", 11.8), s)
        for i, (_, r) in enumerate(R_.iterrows()): x = .55 + i * 1.013; ax.add_patch(Rectangle((fx(x), fy(y)), fx(.95), fy(.88), transform=T, lw=0, color=s.CORAL if r.Points == 3 else g if r.Points == 1 else c2, zorder=3)); bold(tx(ax, s, fx(x + .475), fy(y + .56), f"{r.Goals:.0f}-{r['Goals against']:.0f}", 13.5, ha="center", zorder=5), s); tx(ax, s, fx(x + .475), fy(y + .23), CN(r.away if n == "Home" else r.home), 8.3, ha="center", zorder=5)
    return fig
# 11 transitions
TR = pd.read_parquet(H / "transitions.parquet"); PH = [("ATTACKING_TRANSITION", "Transition"), ("SET_PIECE", "Set piece"), ("IN_POSSESSION", "Settled possession"), ("SECOND_BALL", "Second ball"), ("PENALTY", "Penalty")]
def phase(s):
    w, h = 10.2, 6.4; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Defending transitions", "How NEC concede", "Share of league goals conceded per phase of play, without own goals.", "2025/26 = 53 goals, 2026/27 = 25 goals.", BOTH, 51); legend(s, ax, fx, fy, h - 2.05, [("2026/27", s.CORAL), ("2025/26", second(s))]); T = ax.transAxes
    for i, (k, n) in enumerate(PH):
        y = h - 2.7 - i * .62; tx(ax, s, fx(.55), fy(y), n, 11.5)
        for q, dy, c in (("26-27", .13, s.CORAL), ("25-26", -.13, second(s))): g = PA[(PA.Team == NC) & (PA.season == q)]; tot = sum(g["a_goal_" + p[0]].sum() for p in PH); v = 100 * g["a_goal_" + k].sum() / tot; ax.add_patch(Rectangle((fx(2.75), fy(y + dy - .11)), fx(5.6 * v / 50), fy(.22), transform=T, lw=0, color=c)); tx(ax, s, fx(2.85 + 5.6 * v / 50), fy(y + dy), f"{v:.0f}%  ({g['a_goal_' + k].sum():.0f})", 10)
    return fig
trans = lambda s: bars6(s, "Aemulatio  |  Defending transitions", "Shots allowed from transitions", "Shots allowed per match right after the opponent won the ball.", "White line = league average of that season.", [G.ta[i] for i in IX], "{:.1f}", 6, L6("ta"))
NT = TR[TR.squadId == 814]
def tmap(s):
    w, h = 10.2, 9.7; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Defending transitions", "Where NEC lose the ball before a shot", "Each dot = the place where the opponent won the ball before a shot from a transition.", "Coral = the attack ended in a goal. NEC play from left to right.", BOTH, 51); g = mix(s.CANVAS, s.INK, .4); legend(s, ax, fx, fy, h - 2.05, [("Goal conceded", s.CORAL), ("Shot conceded", second(s))]); px, py = pitch(ax, s, fx, fy, .75, 1.55, 8.7, {}, None, 1)
    for m, c, z, k in ((~NT.goal, second(s), 5, 7), (NT.goal, s.CORAL, 6, 11)): ax.plot([px(v + 52.5) for v in NT.x[m]], [py(v + 34) for v in NT.y[m]], "o", ms=k, color=c, mec=s.CANVAS, mew=.9, alpha=.95, transform=ax.transAxes, zorder=z)
    th = np.linspace(0, 2 * np.pi, 90); ax.plot([px(52.5 + 9.15 * np.cos(t)) for t in th], [py(34 + 9.15 * np.sin(t)) for t in th], color=s.INK, lw=1, alpha=.55, transform=ax.transAxes); ax.annotate("", (fx(6.4), fy(1.27)), (fx(3.8), fy(1.27)), xycoords=ax.transAxes, textcoords=ax.transAxes, arrowprops=dict(arrowstyle="-|>", color=s.MUTED2, lw=1.2)); return fig
# 12
GL = PA[PA.league == E_].groupby(["season", "Team"]).agg(g=("f_goal", "sum"), o=("f_own", "sum"), m=("match", "nunique")); FN = pd.DataFrame(dict(x=XG.f, y=(GL.g - GL.o) / GL.m))
def finish(s):
    w, h = 10.2, 10.2; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Creating and finishing", "Goals scored and expected goals", "Goals and expected goals (xG) per match, without own goals. Each dot = one Eredivisie team in one season.", "Dashed line = as many goals as expected. Above the line = more goals than expected.", BOTH + XC, int(PA[PA.league == E_].match.nunique())); g = mix(s.CANVAS, s.INK, .36); legend(s, ax, fx, fy, h - 2.05, [("NEC", s.CORAL), ("Other teams", g)]); a = axes(fig, s, w, h, 2.4, "xG per match", "Goals per match"); o = FN[[i[1] != NC for i in FN.index]]; a.scatter(o.x, o.y, s=62, color=g, edgecolors=s.CANVAS, lw=.8, zorder=3); a.plot([.9, 2.6], [.9, 2.6], color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); u, v = (FN.loc[(q, NC)] for q in Q); a.annotate("", (v.x, v.y), (u.x, u.y), arrowprops=dict(arrowstyle="-|>", color=s.CORAL, lw=1.8, shrinkA=8, shrinkB=8), zorder=5)
    for r, n in ((u, "NEC 2025/26"), (v, "NEC 2026/27")): a.scatter([r.x], [r.y], s=190, color=s.CORAL, edgecolors=s.CANVAS, lw=1.2, zorder=6); a.annotate(n, (r.x, r.y), xytext=(-12, 0) if "25/26" in n or "2025" in n else (8, -17), ha="right" if "2025" in n else "left", textcoords="offset points", va="center", fontsize=11, color=s.INK, family=s.SANS, zorder=7).set_path_effects(halo(s))
    fin(a, s); return fig
box = lambda s: scat(s, "Aemulatio  |  Creating and finishing", "Number of shots and shots inside the box", "Each dot = one team in one season, 2. Bundesliga and Eredivisie.", "Penalties included. Dashed lines = average.", G.sh, G.boxpct, "Shots per match", "Share of shots from inside the box", {"NEC 2026/27": ("left", 12, 4), "Magdeburg 2024/25": ("left", 12, 3)}, "{:.0f}", "{:.0f}%", yst=5)
# 13
gks = lambda s: bars6(s, "Innovatio  |  Building from the back", "Goal kicks played short", "Share of goal kicks that ended within about 30 metres of the own goal line.", "White line = league average of that season.", [G.gkpct[i] for i in IX], "{:.0f}%", 100, L6("gkpct"))
deep = lambda s: bars6(s, "Innovatio  |  Building from the back", "Passes in the own third", "Passes per match from the own third in settled possession.", "White line = league average of that season.", [AL["Deep circulation"][i] for i in IX], "{:.0f}", 125, L6("Deep circulation", AL))
# 14
swc = lambda s: scat(s, "Innovatio  |  Switches and crosses", "Switches of play and crosses", "Each dot = one team in one season, 2. Bundesliga and Eredivisie. Averages per match.", "Switch = a completed pass that moves the ball at least 30 metres across the pitch. Dashed lines = average.", AL["Crossing"], AL["Switches"], "Crosses per match", "Switches of play per match", {"Magdeburg 2024/25": ("left", 12, 0)})
# 15
_p = pd.read_parquet(H / "players.parquet").fillna(0); _p = _p[_p.season == "26-27"]; PL = _p.groupby("name").sum(numeric_only=True); PL["m"] = _p.groupby("name").match.nunique(); PL["pos"] = PL[[c for c in PL if c.startswith("pos_")]].idxmax(axis=1).str[4:]; PL["own"] = 100 * PL.own3ok / PL.own3; PL["sw"] = 100 * PL.switch / PL["pass"]
PN = {"GOALKEEPER": "goalkeeper", "CENTRAL_DEFENDER": "centre-back", "DEFENSE_MIDFIELD": "midfielder", "CENTRAL_MIDFIELD": "midfielder", "ATTACKING_MIDFIELD": "attacking midfielder", "LEFT_WINGBACK_DEFENDER": "left wing-back", "RIGHT_WINGBACK_DEFENDER": "right wing-back", "CENTER_FORWARD": "striker"}
def plist(s, D_, col, fmt, title, l1, l2, mx, ex=None):
    w, h = 10.2, 3.6 + .46 * len(D_); fig, ax, fx, fy = hd(s, w, h, "Innovatio  |  The players", title, l1, l2, "Eredivisie 2026/27", 17); T = ax.transAxes
    for i, (n, r) in enumerate(D_.iterrows()):
        y = h - 2.15 - i * .46; tx(ax, s, fx(.55), fy(y), n, 11); tx(ax, s, fx(2.75), fy(y), PN[r.pos], 9.8, s.MUTED2); ax.add_patch(Rectangle((fx(4.45), fy(y - .15)), fx(4.1 * r[col] / mx), fy(.3), transform=T, lw=0, color=s.CORAL)); tx(ax, s, fx(9.65), fy(y), fmt(r), 10.8, ha="right")
    return fig
O3 = PL[PL.own3 >= 40].sort_values("own", ascending=False); SWP = PL[(PL["pass"] >= 250)].sort_values("sw", ascending=False).head(10)
own3 = lambda s: plist(s, O3, "own", lambda r: f"{r.own:.0f}%  ({r.own3:.0f})", "Passing in the own third", "Pass completion from the own third in settled possession.", "Number of passes in brackets. Players with at least 40 of these passes.", 100)
swp = lambda s: plist(s, SWP, "sw", lambda r: f"{r.sw:.1f}  ({r.switch:.0f})", "Who switches the play at NEC", "Completed switches of play per 100 passes.", "Number of switches in brackets. Top 10 of players with at least 250 passes.", 3.2)
# 16
def three(s):
    w, h = 10.2, 5.6; fig, ax, fx, fy = hd(s, w, h, "Imitatio, aemulatio, innovatio", "Three numbers to follow until May", "NEC in 2026/27, up to the winter break.", "Titz = the average of his four full 2. Bundesliga seasons.", ALLQ.replace("2025/26 and ", ""), 153); hp = [PA[(PA.Team == t) & (PA.season == q) & (PA.home == t)].Points.mean() for t, q in S5[:4]]; R_ = [("Points per home match", HM[HM.home == NC].Points.mean(), np.mean(hp), "{:.2f}"), ("Transition shots allowed", G.ta[NX[1]], np.mean([G.ta[i] for i in TZ]), "{:.1f}"), ("Goal kicks played short", G.gkpct[NX[1]], np.mean([G.gkpct[i] for i in TZ]), "{:.0f}%")]
    if "Navy" in sys.argv: print("three", R_)
    for i, (n, a, b, f) in enumerate(R_): x = .55 + i * 3.1; ax.add_patch(Rectangle((fx(x), fy(1.15)), fx(2.95), fy(2.35), transform=ax.transAxes, lw=0, color=mix(s.CANVAS, s.INK, .07))); bold(tx(ax, s, fx(x + .2), fy(3.15), n, 11.2), s); tx(ax, s, fx(x + .2), fy(2.35), f.format(a), 30, s.CORAL); tx(ax, s, fx(x + .2), fy(1.9), "NEC", 10, s.MUTED2); bold(tx(ax, s, fx(x + 1.75), fy(2.35), f.format(b), 20), s); tx(ax, s, fx(x + 1.75), fy(1.9), "Titz", 10, s.MUTED2)
    return fig
def teams(s):
    w, h = 10.2, 6.0; fig, ax, fx, fy = hd(s, w, h, "Data", "The teams in this article", "Six team seasons under Christian Titz and Dick Schreuder, league matches only.", "2026/27 = up to the winter break.", ALLQ, N6); T = ax.transAxes; pos = [11, 14, 5, 4, 3, 8]
    for x, n in ((3.4, "Coach"), (6.6, "Matches"), (8.0, "Points"), (9.65, "Position")): tx(ax, s, fx(x), fy(h - 2.0), n, 10, s.MUTED2, ha="left" if n == "Coach" else "right")
    for i, (l, k) in enumerate(zip(LAB, IX)):
        y = h - 2.42 - i * .43; ax.plot([fx(.5), fx(9.7)], [fy(y - .215)] * 2, color=s.HAIR, lw=.8, transform=T); ax.plot([fx(.62)], [fy(y)], "o", ms=8, color=s.CORAL if i < 4 else second(s), transform=T); bold(tx(ax, s, fx(.85), fy(y), l, 11.2), s); tx(ax, s, fx(3.4), fy(y), "Christian Titz" if i < 4 else "Dick Schreuder", 11); g = PA[(PA.Team == k[2]) & (PA.season == k[1])]
        for x, v in ((6.6, len(g)), (8.0, int(g.Points.sum())), (9.65, pos[i])): tx(ax, s, fx(x), fy(y), str(v), 11.2, ha="right")
    return fig
JOBS = [(2, "teams", teams), (5, "titz_development", develop), (6, "possession_field_tilt", dom), (7, "back_three", b3), (8, "defending_zones", defmap), (10, "nec_home_away_results", home), (11, "nec_goals_conceded_phase", phase), (11, "transition_shots_allowed", trans), (11, "nec_transition_map", tmap), (12, "goals_vs_xg", finish), (12, "shots_inside_box", box), (13, "short_goal_kicks", gks), (13, "own_third_passes", deep), (14, "switches_crosses", swc), (15, "own_third_players", own3), (15, "switch_players", swp), (16, "three_numbers", three)]
if __name__ == "__main__":
    if "Navy" in sys.argv:
        for c in ("sh", "boxpct", "ta"): r = G[c].groupby(level=[0, 1]).rank(ascending=False); print(c, [(l, round(G[c][i], 1), int(r[i])) for l, i in zip(LAB, IX)])
        k = pd.read_parquet(H / "gk.parquet"); k = k.groupby(["league", "season", "squadId"])[["n", "ok"]].sum(); k["p"] = 100 * k.ok / k.n; rr = k.p.groupby(level=[0, 1]).rank(ascending=False); print("gk", [(l, round(k.p[LG(t), q, sid(t, q)], 1), int(rr[LG(t), q, sid(t, q)])) for l, (t, q) in zip(LAB, S5)])
        z = pd.cut(NT.x, [-60, -17.5, 0, 17.5, 60], labels=["own3", "ownmid", "oppmid", "final3"]); print(len(NT), NT.goal.sum(), z.value_counts().to_dict(), z[NT.goal].value_counts().to_dict(), "own half losses", (NT.x < 0).mean()); e = TR[TR.league == E_]; print("league final3", (e.x > 17.5).mean()); print("fin", FN.xs(NC, level=1).round(2)); print("def final third", {n: round(dz(t, q)[[4, 5]].sum(), 1) for n, (t, q) in zip(LAB, S5)})
    for n, nm, f in [j for j in JOBS if not os.environ.get("ONLY") or j[1] in os.environ["ONLY"].split(",")]: render_all(f, f"section{n}_{nm}", str(Path(sys.argv[1]) / f"Section {n}"), themes=sys.argv[2:], dpi=200)
