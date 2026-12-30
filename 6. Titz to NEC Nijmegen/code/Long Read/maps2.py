"""Second set of pitch visuals. python maps2.py <out> <Theme> ...   ONLY= for a subset."""
from maps import *
from matplotlib.colors import LinearSegmentedColormap as LC
EV["player"] = EV.player.replace("Dusan Tadic", "Dušan Tadić"); NP = one(("Eredivisie", "25-26", 814)); PRT = []
S_ = XS.merge(XS.groupby("match_id").squad_id.unique().rename("ids"), on="match_id"); S_["opp"] = [next((i for i in a if i != q), None) for a, q in zip(S_.ids, S_.squad_id)]; CA = S_[(S_.league == "Eredivisie") & (S_.opp == 814)]
def conceded(s):
    w, h = 10.2, 7.3; fig, ax, fx, fy = hd(s, w, h, EYE, "The shots NEC concede", "All shots by opponents in the league, penalties included. Bigger dot = higher xG.", "2025/26: 34 matches. 2026/27: 17 matches.", BOTH + XC, 51); legend(s, ax, fx, fy, h - 2.05, [("Goal conceded", s.CORAL), ("No goal", mix(s.CANVAS, s.INK, .45))]); T = ax.transAxes
    for L, q, n in ((.55, "25-26", "NEC 2025/26"), (5.25, "26-27", "NEC 2026/27")):
        d = CA[CA.season == q]; X, Y = half(ax, s, fx, fy, L, 1.55, 4.4); m = d.match_id.nunique()
        for g, c, z, al in ((0, mix(s.CANVAS, s.INK, .45), 4, .55), (1, s.CORAL, 6, .92)): v = d[(d.goal == g) & (d.x > 10)].sort_values("xg", ascending=False); ax.scatter([X(a) for a in v.y], [Y(a) for a in v.x], s=14 + 330 * v.xg, color=c, alpha=al, edgecolors=s.CANVAS, lw=.6, transform=T, zorder=z)
        bold(tx(ax, s, fx(L), fy(4.62), n, 12), s); tx(ax, s, fx(L), fy(1.25), f"{len(d) / m:.1f} shots per match  |  {d.xg.mean():.2f} xG per shot  |  {(d.xg >= .3).sum() / m:.1f} chances of 0.30 xG or more", 9.3)
    return fig
g_x = XS[XS.league == "Eredivisie"].groupby(["match_id", "squad_id"]).xg.sum(); _m = DT[DT.Team == NC].sort_values("date")[["date", "season", "match"]]; TR_ = _m.assign(f=[g_x.get((m, 814), 0) for m in _m.match], a=[g_x[m].drop(814, errors="ignore").sum() for m in _m.match]).reset_index(drop=True); TR_["rf"] = TR_.f.rolling(6).mean(); TR_["ra"] = TR_.a.rolling(6).mean()
def trend(s):
    w, h = 10.2, 8.2; fig, ax, fx, fy = hd(s, w, h, EYE, "NEC's chances over time", "Expected goals (xG) for and against, average of the last six league matches.", "Every point = one match under Schreuder. Dashed line = start of 2026/27.", BOTH + XC, 51); c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("xG created", s.CORAL), ("xG allowed", c2)]); a = axes(fig, s, w, h, 2.5, "League match under Schreuder", "xG per match"); d = TR_.dropna(); x = d.index + 1
    a.fill_between(x, d.rf, d.ra, where=d.rf >= d.ra, interpolate=True, color=s.CORAL, alpha=.18, lw=0); a.fill_between(x, d.rf, d.ra, where=d.rf < d.ra, interpolate=True, color=c2, alpha=.25, lw=0); a.plot(x, d.rf, color=s.CORAL, lw=3); a.plot(x, d.ra, color=c2, lw=3); a.axvline(34.5, color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); a.set_xlim(5, 52); a.set_ylim(.6, 3.1); fin(a, s); return fig
def _rg(ax, s, d, px, py, n):
    q = d[d.type.isin(["INTERCEPTION", "LOOSE_BALL_REGAIN"])]; c = s.CORAL if "Titz" in n else second(s); hi = q.x > 17.5; ax.add_patch(Rectangle((px(70), py(0)), px(105) - px(70), py(68) - py(0), transform=ax.transAxes, lw=0, color=mix(s.CANVAS, s.INK, .08), zorder=1))
    ax.plot([px(v + 52.5) for v in q.x[~hi]], [py(v + 34) for v in q.y[~hi]], "o", ms=2.2, color=mix(s.CANVAS, s.INK, .4), alpha=.45, transform=ax.transAxes, zorder=3, mew=0); ax.plot([px(v + 52.5) for v in q.x[hi]], [py(v + 34) for v in q.y[hi]], "o", ms=4.6, color=c, mec=s.CANVAS, mew=.4, alpha=.9, transform=ax.transAxes, zorder=5); return f"{hi.sum() / 17:.1f} per match in the final third"
regains = lambda s: two(s, "Imitatio  |  Defending high", "Where both teams win the ball back", "Interceptions and loose balls won. Coloured dots = in the final third.", "17 matches per team: Hannover's last 17 of the season, NEC's first 17.", _rg, 6.4)[0]
SP = pd.read_parquet(LR / "sp_team.parquet"); SR = SP.groupby(level=[0, 1])[["xfm", "xam"]].rank(ascending=False); SK = [("2. Bundesliga", q, 452) for q in ("22-23", "23-24", "24-25")] + [HN_, ("Eredivisie", "25-26", 814), NE_]
def setp(s):
    w, h = 10.2, 6.9; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Set pieces", "Set pieces under both coaches", "Expected goals (xG) from set pieces per match, without penalties: allowed on the left, created on the right.", "Number in brackets = rank in the league that season, 1 = the most.", "2. Bundesliga and Eredivisie" + XC, N6); T = ax.transAxes; c2 = second(s); k = 3.0 / .7; cx = 5.85; bold(tx(ax, s, fx(cx - .2), fy(h - 2.1), "Allowed", 11.5, ha="right"), s); bold(tx(ax, s, fx(cx + .2), fy(h - 2.1), "Created", 11.5), s)
    for i, (q, l) in enumerate(zip(SK, LAB)):
        y = h - 2.65 - i * .5 - (.18 if i > 3 else 0); c = s.CORAL if i < 4 else c2; f, a = SP.xfm[q], SP.xam[q]; tx(ax, s, fx(.55), fy(y), l, 11); ax.add_patch(Rectangle((fx(cx + .03), fy(y - .17)), fx(f * k), fy(.34), transform=T, lw=0, color=c)); ax.add_patch(Rectangle((fx(cx - .03 - a * k), fy(y - .17)), fx(a * k), fy(.34), transform=T, lw=0, color=mix(s.CANVAS, c, .5)))
        tx(ax, s, fx(cx + .13 + f * k), fy(y), f"{f:.2f} ({SR.xfm[q]:.0f})", 10.3); tx(ax, s, fx(cx - .13 - a * k), fy(y), f"{a:.2f} ({SR.xam[q]:.0f})", 10.3, ha="right").set_path_effects(halo(s, .1))
    return fig
CN_ = pd.concat([NP, NV]); CK = CN_[(CN_.type == "CORNER") & CN_.x2.notna()].copy(); _sh = CN_[CN_.type == "SHOT"]; CK["shot"] = [((_sh.match == r.match) & (_sh.period == r.period) & (_sh.t > r.t) & (_sh.t <= r.t + 10)).any() for r in CK.itertuples()]
def corners(s):
    w, h = 10.2, 7.3; fig, ax, fx, fy = hd(s, w, h, "Aemulatio  |  Set pieces", "Where NEC's corners land", "All NEC corners in 2025/26 and 2026/27. Dot = where the first ball ends.", "Coral = NEC had a shot within 10 seconds.", BOTH, 51); legend(s, ax, fx, fy, h - 2.05, [("Shot", s.CORAL), ("No shot", mix(s.CANVAS, s.INK, .45))]); T = ax.transAxes
    for L, d, n in ((.55, CK[CK.y > 0], "From the left"), (5.25, CK[CK.y < 0], "From the right")):
        X, Y = half(ax, s, fx, fy, L, 1.55, 4.4)
        for g, c, z, m in ((False, mix(s.CANVAS, s.INK, .45), 4, 5), (True, s.CORAL, 6, 7)): v = d[(d.shot == g) & (d.x2 > 10)]; ax.plot([X(a) for a in v.y2], [Y(a) for a in v.x2], "o", ms=m, color=c, alpha=.85, mec=s.CANVAS, mew=.6, transform=T, zorder=z)
        bold(tx(ax, s, fx(L), fy(4.62), n, 12), s); tx(ax, s, fx(L), fy(1.25), f"{len(d)} corners  |  {100 * d.shot.mean():.0f}% led to a shot", 10); PRT.append((n, len(d), d.shot.mean(), d.player.value_counts().head(3).to_dict()))
    return fig
def _cr(ax, s, d, px, py, n):
    q = d[(d.type == "PASS") & d.action.isin(["HIGH_CROSS", "LOW_CROSS"]) & d.x2.notna()]; c = s.CORAL if "Titz" in n else second(s)
    for r in q.itertuples(): ax.plot([px(r.x + 52.5), px(r.x2 + 52.5)], [py(r.y + 34), py(r.y2 + 34)], color=c if r.ok else mix(s.CANVAS, s.INK, .35), lw=1.3 if r.ok else .7, alpha=.8 if r.ok else .35, transform=ax.transAxes, zorder=4 if r.ok else 3)
    ax.plot([px(v + 52.5) for v in q.x[q.ok]], [py(v + 34) for v in q.y[q.ok]], "o", ms=4, color=c, mec=s.CANVAS, mew=.4, transform=ax.transAxes, zorder=5); return f"{len(q) / 17:.0f} per match, {100 * q.ok.mean():.0f}% completed"
crosses = lambda s: two(s, "Innovatio  |  Switches instead of crosses", "Crosses on the pitch", "Coloured = completed cross, dot = where the cross came from. Grey = not completed.", "17 matches per team: Hannover's last 17 of the season, NEC's first 17.", _cr, 6.4)[0]
def keepers(s):
    w, h = 10.2, 7.2; fig, ax, fx, fy = hd(s, w, h, "Innovatio  |  The players", "Passing by both goalkeepers", "Passes of Nahuel Noll and Gonzalo Crettaz in 15 league matches, without goal kicks. Dot = where the pass ends.", "Long = 30 metres or more.", F2, 30); legend(s, ax, fx, fy, h - 2.05, [("Completed", s.CORAL), ("Not completed", mix(s.CANVAS, s.INK, .45))]); T = ax.transAxes
    for L, d, n in ((.55, HV[(HV.player == "Nahuel Noll")], "Noll, Hannover 2025/26"), (5.25, NV[NV.player == "Gonzalo Crettaz"], "Crettaz, NEC 2026/27")):
        a = d[(d.type == "PASS") & d.x2.notna()]; dist = np.hypot(a.x2 - a.x, a.y2 - a.y); lg = dist >= 30; o = DT[DT.match.isin(a.match)].drop_duplicates("match").sort_values("date").match.tolist()[-15:]; p = a[a.match.isin(o)]; px, py = pitch(ax, s, fx, fy, L, 1.45, 4.4, {}, None, 1)
        for ok, c, z in ((False, mix(s.CANVAS, s.INK, .45), 3), (True, s.CORAL, 4)):
            v = p[p.ok == ok]; [ax.plot([px(r.x + 52.5), px(r.x2 + 52.5)], [py(r.y + 34), py(r.y2 + 34)], color=c, lw=.6, alpha=.16, transform=T, zorder=z) for r in v.itertuples()]; ax.plot([px(t + 52.5) for t in v.x2], [py(t + 34) for t in v.y2], "o", ms=3.4, color=c, alpha=.85, mec=s.CANVAS, mew=.3, transform=T, zorder=z + 1)
        bold(tx(ax, s, fx(L), fy(4.5), n, 12), s); tx(ax, s, fx(L), fy(1.15), f"Season: {100 * lg.mean():.0f}% long  |  short {100 * a.ok[~lg].mean():.0f}% completed  |  long {100 * a.ok[lg].mean():.0f}% completed", 9.3); PRT.append((n, len(a), a.match.nunique(), len(o)))
    return fig
def quad(s, eye, title, l1, l2, items, dr, ft, nm_, h=9.6):
    w = 10.2; fig, ax, fx, fy = hd(s, w, h, eye, title, l1, l2, ft, nm_)
    for i, it in enumerate(items): L, B0 = (.55, 5.25)[i % 2], (4.62, 1.05)[i // 2]; t = dr(fig, ax, s, it, fx, fy, L, B0, w, h); bold(tx(ax, s, fx(L), fy(B0 + 3.08), it[0], 12), s); tx(ax, s, fx(L + 4.4), fy(B0 + 3.08), t, 10, s.MUTED, ha="right")
    return fig
def _pg(fig, ax, s, it, fx, fy, L, B0, w, h):
    px, py = pitch(ax, s, fx, fy, L, B0, 4.4, {}, None, 1); g = NV[(NV.player == it[1]) & (NV.type == "PASS") & NV.x2.notna()]; q = g[g.ok & ((np.hypot(52.5 - g.x, g.y) - np.hypot(52.5 - g.x2, g.y2)) >= 10)]
    for r in q.itertuples(): ax.annotate("", (px(r.x2 + 52.5), py(r.y2 + 34)), (px(r.x + 52.5), py(r.y + 34)), xycoords=ax.transAxes, textcoords=ax.transAxes, arrowprops=dict(arrowstyle="-|>", color=s.CORAL, lw=1, alpha=.75, mutation_scale=7, shrinkA=0, shrinkB=0), zorder=5)
    PRT.append((it[1], len(q), g.match.nunique(), round(100 * len(q) / len(g), 1))); return f"{100 * len(q) / len(g):.0f} per 100 passes"
forward = lambda s: quad(s, "Innovatio  |  The players", "Who can play the ball forward?", "Completed passes that bring the ball at least 10 metres closer to the opponent's goal, 2026/27.", "NEC play from left to right.", [("Ahmetcan Kaplan",) * 2, ("Tobias Storm",) * 2, ("Deveron Fonville",) * 2, ("Darko Nejašmić",) * 2], _pg, "Eredivisie 2026/27", 17)
def _ht(fig, ax, s, it, fx, fy, L, B0, w, h):
    d = EV[(EV.player == it[1]) & (EV.season == it[2]) & EV.type.isin(["PASS", "RECEPTION", "DRIBBLE", "SHOT"])]; a = fig.add_axes([L / w, B0 / h, 4.4 / w, 4.4 * 68 / 105 / h]); c = s.CORAL if it[3] else second(s); ln = np.linspace(0, 1, 5)
    a.hexbin(d.x + 52.5, d.y + 34, gridsize=(17, 6), extent=(0, 105, 0, 68), cmap=LC.from_list("t", [mix(s.CANVAS, s.INK, .05), mix(s.CANVAS, c, .55), c, mix(c, "#FFFFFF", .5)]), edgecolors=s.CANVAS, linewidths=1.2, mincnt=0); a.set_xlim(0, 105); a.set_ylim(0, 68); a.axis("off"); a.set_zorder(0); ax.set_zorder(2); ax.patch.set_alpha(0); pitch(ax, s, fx, fy, L, B0, 4.4, {}, None, 1)
    v = 100 * (d.y.abs() > 20.16).mean(); PRT.append((it[1], len(d), d.match.nunique(), round(v))); return f"{v:.0f}% on the sides"
heat = lambda s: quad(s, "Innovatio  |  The players", "Where the forwards touch the ball", "Touches in league matches. Brighter = more touches. All teams play from left to right.", "On the sides = wider than the penalty area.", [("Yokota, Hannover 2025/26", "Daisuke Yokota", "25-26", 1), ("Rochelt, Hannover 2025/26", "Jannik Rochelt", "25-26", 1), ("Chery, NEC 2026/27", "Tjaronn Chery", "26-27", 0), ("Tadić, NEC 2026/27", "Dušan Tadić", "26-27", 0)], _ht, F2, 51)
J2 = [("shots_conceded", conceded), ("xg_trend", trend), ("regains", regains), ("set_pieces", setp), ("corners", corners), ("crosses_map", crosses), ("goalkeepers", keepers), ("forward_passes", forward), ("forwards_touches", heat)]
if __name__ == "__main__":
    for n, f in [j for j in J2 if not os.environ.get("ONLY") or j[0] in os.environ["ONLY"].split(",")]: render_all(f, "map_" + n, sys.argv[1], themes=sys.argv[2:], dpi=200)
    print(PRT); d = TR_; print(d.groupby("season")[["f", "a"]].mean()); print(d[["rf", "ra"]].round(2).T.to_string()); print("negative rolling:", [int(i) + 1 for i in d.index[d.rf < d.ra]]); print("last8", d.tail(8)[["f", "a"]].mean(), d.iloc[34:43][["f", "a"]].mean()); print("corner total", len(CK), CK.shot.mean(), CK.player.value_counts().head(3).to_dict()); sys.stdout.flush(); os._exit(0)
