"""Section 3 visuals: what Schreuder leaves behind. python legacy.py <out> <Theme> ..."""
import sys, os, json, gzip
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "Style Pizzas")); os.chdir(H.parent / "Style Pizzas"); from nec_visuals import *
import nec_visuals as nv
NC = "NEC Nijmegen"; E_ = "Eredivisie"; Q = ["25-26", "26-27"]
P = pd.read_parquet(H.parent / "Article/perf.parquet"); P = P[P.league.str.contains(E_)]; ST = pd.read_parquet(H.parent / "Style Pizzas/style_per_match.parquet"); ST = ST[ST.league.str.contains(E_) & ST.season.isin(Q)]
SHORT = lambda t: {"PSV Eindhoven": "PSV", "Feyenoord Rotterdam": "Feyenoord", "FC Twente Enschede": "FC Twente", "Ajax Amsterdam": "Ajax", "AZ Alkmaar": "AZ", "Fortuna Sittard": "Fortuna Sittard", "Go Ahead Eagles Deventer": "Go Ahead Eagles", "Willem II Tilburg": "Willem II", "SC Cambuur Leeuwarden": "SC Cambuur", "SC Telstar": "Telstar", "NEC Nijmegen": "NEC", "PEC Zwolle": "PEC Zwolle"}.get(t, t)
def hd(s, w, h, eye, title, l1, l2, ft, n):
    o = nv.FT, nv.N_MATCH; nv.FT, nv.N_MATCH = ft, n; r = head(s, w, h, eye, title, l1, l2); nv.FT, nv.N_MATCH = o; return r
EYE = "NEC under Schreuder"; BOTH = "Eredivisie 2025/26 and 2026/27"
def tx(ax, s, x, y, t, z=10.8, c=None, **k): return ax.text(x, y, t, transform=ax.transAxes, fontsize=z, color=c or s.INK, family=s.SANS, va="center", **k)
def bold(t, s, c=None): t.set_path_effects([pe.withStroke(linewidth=.6, foreground=c or s.INK)]); return t
# 1 ranks
M = [("Field Tilt", "Field tilt", "{:.0f}%"), ("Def line height", "Height of the centre-backs", "{:.0f} m"), ("Possession", "Possession", "{:.0f}%"), ("PPDA", "Pressing intensity (PPDA)", "{:.1f}"), ("High Press", "Defending in the final third", "{:.0f}%"), ("Counterpress", "Balls won back in 5 seconds", "{:.0f}%"), ("Crossing", "Crosses", "{:.0f}"), ("Wing play", "Passes from wide areas", "{:.0f}"), ("Box entries", "Box entries", "{:.0f}"), ("Shots", "Shots", "{:.0f}"), ("Deep circulation", "Passes in the own third", "{:.0f}")]
TM = ST.groupby(["season", "Team"])[[m[0] for m in M]].mean(); RK = TM.groupby(level=0).rank(ascending=False, method="min"); RK["PPDA"] = TM["PPDA"].groupby(level=0).rank(method="min")
def ranks(s):
    w, h = 10.2, 9.0; fig, ax, fx, fy = hd(s, w, h, EYE, "How Schreuder's NEC rank in the Eredivisie", "NEC's rank among the 18 Eredivisie teams, averages per match. 1 = the most in the league.", "PPDA: 1 = the most intense pressing. Values on the right = 2025/26 and 2026/27.", BOTH, int(ST.match_id.nunique()))
    c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("2026/27", s.CORAL), ("2025/26", c2)]); x0, full, top, st = 3.45, 4.6, h - 2.95, .435; X = lambda v: fx(x0 + full * (v - 1) / 17)
    for v in (1, 6, 12, 18): ax.plot([X(v)] * 2, [fy(top + .2), fy(top - 10 * st - .2)], color=s.HAIR, lw=.8, transform=ax.transAxes); tx(ax, s, X(v), fy(top + .35), str(v), 9.5, s.MUTED2, ha="center")
    tx(ax, s, fx(8.95), fy(top + .35), "2025/26", 9.5, s.MUTED2, ha="right"); tx(ax, s, fx(9.65), fy(top + .35), "2026/27", 9.5, s.MUTED2, ha="right")
    for i, (m, n, f) in enumerate(M):
        y = fy(top - i * st); a, b = (RK.loc[(q, NC), m] for q in Q); tx(ax, s, fx(.55), y, n); ax.plot([X(a), X(b)], [y, y], color=s.INK, lw=1.2, alpha=.6, transform=ax.transAxes, zorder=3)
        ax.plot([X(a)], [y], "o", ms=14 if a == b else 11, color=c2, mec=s.CANVAS, mew=1, transform=ax.transAxes, zorder=4); ax.plot([X(b)], [y], "o", ms=8.5 if a == b else 11, color=s.CORAL, mec=s.CANVAS, mew=1, transform=ax.transAxes, zorder=5)
        for q, xx in zip(Q, (8.95, 9.65)): tx(ax, s, fx(xx), y, f.format(TM.loc[(q, NC), m]), 10.5, ha="right")
    return fig
# 2 field tilt
def tilt(s):
    t = TM.loc["26-27", "Field Tilt"].sort_values(ascending=False); w, h = 10.2, 10.4; fig, ax, fx, fy = hd(s, w, h, EYE, "Field tilt in the Eredivisie", "Field tilt = a team's share of all passes made in the final third, average per match, 2026/27.", "Dashed line = 50%, an equal share for both teams.", "Eredivisie 2026/27", int(ST[ST.season == "26-27"].match_id.nunique())); g = mix(s.CANVAS, s.INK, .36); x0, full, top, st = 2.6, 6.6, h - 2.2, .4; X = lambda v: fx(x0 + full * v / 75)
    for i, (n, v) in enumerate(t.items()):
        y, me = top - i * st, n == NC; ax.add_patch(Rectangle((X(0), fy(y - .14)), X(v) - X(0), fy(.28), transform=ax.transAxes, lw=0, color=s.CORAL if me else g, zorder=3)); a = tx(ax, s, fx(.55), fy(y), SHORT(n), 11); b = tx(ax, s, fx(9.65), fy(y), f"{v:.0f}%", 10.8, ha="right", zorder=6); b.set_path_effects([pe.withStroke(linewidth=4, foreground=s.CANVAS)]); [bold(q, s) for q in (a, b) if me]
    ax.plot([X(50)] * 2, [fy(top + .25), fy(top - 17 * st - .25)], color=s.INK, lw=1, ls=(0, (4, 3)), transform=ax.transAxes, zorder=4); return fig
# 3 zones
NID = int(ST[ST.Team == NC].squad_id.mode()[0]); Z = pd.read_parquet(H / "zones.parquet"); Z["share"] = 100 * Z.n / Z.groupby(["season", "match", "squadId"]).n.transform("sum"); g_ = Z.pivot_table(index=["season", "squadId", "match"], columns=["zx", "zy"], values="share", fill_value=0).groupby(level=[0, 1]).mean(); DZ = (g_.xs(NID, level=1) - g_[g_.index.get_level_values(1) != NID].groupby(level=0).mean()).mean(); NZ = g_.xs(NID, level=1).mean()
def zones(s):
    w, h = 10.2, 9.7; fig, ax, fx, fy = hd(s, w, h, EYE, "Where NEC have the ball", "Share of NEC's passes, dribbles and shots per zone, compared with the average of the other Eredivisie teams.", "Difference in percentage points. Average of 2025/26 and 2026/27. NEC play from left to right.", BOTH, int(Z.match.nunique()))
    L, B, W_, H_ = .75, 1.55, 8.7, 8.7 * 68 / 105; cw, ch = W_ / 6, H_ / 5; c2 = second(s); mx = DZ.abs().max(); T = ax.transAxes
    legend(s, ax, fx, fy, h - 2.05, [("More than average", s.CORAL), ("Less than average", c2)])
    for (i, j), v in DZ.items():
        ax.add_patch(Rectangle((fx(L + i * cw), fy(B + j * ch)), fx(cw), fy(ch), transform=T, lw=1.5, edgecolor=s.CANVAS, facecolor=mix(s.CANVAS, s.CORAL if v > 0 else c2, .08 + .82 * abs(v) / mx), zorder=2)); bold(tx(ax, s, fx(L + (i + .5) * cw), fy(B + (j + .5) * ch), ("0.0" if abs(v) < .05 else f"{v:+.1f}".replace("-", "−")), 12.5, ha="center", zorder=6), s)
    ln = dict(color=s.INK, lw=1.1, alpha=.6, transform=T, zorder=4); px = lambda x: fx(L + x / 105 * W_); py = lambda y: fy(B + y / 68 * H_)
    for xs, ys in (([0, 105, 105, 0, 0], [0, 0, 68, 68, 0]), ([52.5, 52.5], [0, 68]), ([0, 16.5, 16.5, 0], [13.84, 13.84, 54.16, 54.16]), ([105, 88.5, 88.5, 105], [13.84, 13.84, 54.16, 54.16])): ax.plot([px(x) for x in xs], [py(y) for y in ys], **ln)
    th = np.linspace(0, 2 * np.pi, 90); ax.plot([px(52.5 + 9.15 * np.cos(t)) for t in th], [py(34 + 9.15 * np.sin(t)) for t in th], **ln)
    ax.annotate("", (fx(6.4), fy(1.27)), (fx(3.8), fy(1.27)), xycoords=T, textcoords=T, arrowprops=dict(arrowstyle="-|>", color=s.MUTED2, lw=1.2)); return fig
# 4 xG
_x = pd.read_csv(H / "Long Read/xd_team.csv" if (H / "Long Read").exists() else H / "xd_team.csv"); XDT = _x  # xDanger 3.1 xG, from xd_xg.py + xd_check.py
XG = _x[_x.league == "Eredivisie"].set_index(["season", "Team"])[["f", "a", "m"]]; XC = "  |  xG: Waltzing Analytics xDanger 3.1"
def xg(s):
    w, h = 10.2, 10.4; fig, ax, fx, fy = hd(s, w, h, EYE, "Chances created and allowed", "Expected goals (xG) per match, for and against. Each dot = one Eredivisie team in one season.", "Dashed lines = average. Bottom right = many chances created, few allowed.", BOTH + XC, int(P[P.season.isin(Q)].match.nunique())); g, c2 = mix(s.CANVAS, s.INK, .36), second(s); legend(s, ax, fx, fy, h - 2.05, [("NEC", s.CORAL), ("Other teams 2026/27", c2), ("Other teams 2025/26", g)])
    a = fig.add_axes([1.1 / w, 1.4 / h, 8.6 / w, 6.6 / h]); a.set_facecolor(s.CANVAS); [v.set_visible(False) for v in a.spines.values()]; a.grid(color=s.HAIR, lw=.7); a.set_axisbelow(True); a.tick_params(length=0, labelsize=9.5, colors=s.MUTED2); O = XG[[i[1] != NC for i in XG.index]]
    for q, c in zip(Q, (g, c2)): a.scatter(O.loc[q].f, O.loc[q].a, s=75, color=c, edgecolors=s.CANVAS, lw=.8, zorder=3)
    a.axvline(XG.f.mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); a.axhline(XG.a.mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); u, v = XG.loc[(Q[0], NC)], XG.loc[(Q[1], NC)]
    a.annotate("", (v.f, v.a), (u.f, u.a), arrowprops=dict(arrowstyle="-|>", color=s.CORAL, lw=1.8, shrinkA=8, shrinkB=8), zorder=5); a.scatter([u.f, v.f], [u.a, v.a], s=190, color=s.CORAL, edgecolors=s.CANVAS, lw=1.2, zorder=6)
    for r, t in ((u, "NEC 2025/26"), (v, "NEC 2026/27")): a.annotate(t, (r.f, r.a), xytext=(12, 0), textcoords="offset points", va="center", fontsize=11, color=s.INK, family=s.SANS, zorder=7).set_path_effects([pe.withStroke(linewidth=3, foreground=s.CANVAS), pe.withStroke(linewidth=.5, foreground=s.INK)])
    a.set_xlabel("xG created per match", fontsize=11, color=s.INK, family=s.SANS, labelpad=8); a.set_ylabel("xG allowed per match", fontsize=11, color=s.INK, family=s.SANS, labelpad=8); [t.set_family(s.SANS) for t in a.get_xticklabels() + a.get_yticklabels()]; return fig
# 5 points race
N = P[P.Team == NC].sort_values("date"); CU = {q: N[N.season == q].Points.cumsum().tolist() for q in Q}
def race(s):
    w, h = 10.2, 8.4; fig, ax, fx, fy = hd(s, w, h, EYE, "NEC's points under Schreuder", "Cumulative league points per match played, 2025/26 and 2026/27.", "Dotted line = after 17 matches.", BOTH, len(N)); c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("2026/27", s.CORAL), ("2025/26", c2)]); a = fig.add_axes([1.1 / w, 1.4 / h, 8.3 / w, 4.7 / h]); a.set_facecolor(s.CANVAS); [v.set_visible(False) for v in a.spines.values()]; a.grid(color=s.HAIR, lw=.7); a.set_axisbelow(True); a.tick_params(length=0, labelsize=9.5, colors=s.MUTED2); a.set_xlim(0, 36); a.set_ylim(0, 65); a.set_xticks([0, 5, 10, 15, 20, 25, 30, 34]); a.axvline(17, color=s.INK, lw=1, ls=":", alpha=.7)
    for q, c in zip(Q, (c2, s.CORAL)):
        a.plot(range(len(CU[q]) + 1), [0] + CU[q], color=c, lw=2.8, zorder=4)
        for k in sorted({17, len(CU[q])}): a.plot([k], [CU[q][k - 1]], "o", ms=9, color=c, mec=s.CANVAS, zorder=5); a.annotate(str(CU[q][k - 1]), (k, CU[q][k - 1]), xytext=(9, -11 if q == Q[1] else (0 if k == 34 else 10)), textcoords="offset points", ha="left" if q == Q[1] or k == 34 else "right", va="center", fontsize=12, color=s.INK, family=s.SANS, zorder=7).set_path_effects([pe.withStroke(linewidth=3, foreground=s.CANVAS), pe.withStroke(linewidth=.5, foreground=s.INK)])
    a.set_xlabel("Matches played", fontsize=11, color=s.INK, family=s.SANS, labelpad=8); a.set_ylabel("Points", fontsize=11, color=s.INK, family=s.SANS, labelpad=8); [t.set_family(s.SANS) for t in a.get_xticklabels() + a.get_yticklabels()]; return fig
ONLY = [o for o in __import__('os').environ.get('ONLY', '').split(',') if o]
if __name__ == "__main__":
    if "Navy" in sys.argv: print(RK.xs(NC, level=1).T.join(TM.xs(NC, level=1).T.round(1), rsuffix=" v")); print("tilt", TM.loc["26-27", "Field Tilt"].nlargest(4).round(1).to_dict()); print(DZ.unstack(0).iloc[::-1].round(1)); print("NEC id", NID, ST[ST.squad_id == NID].Team.unique(), "final third share", NZ.loc[4:].sum().round(1)); print(XG.xs(NC, level=1).round(2), XG.groupby(level=0).rank(ascending=False).xs(NC, level=1), XG.mean().round(2).to_dict()); A = P[P.season.isin(Q)].groupby(["season", "Team"])[["Goals", "f_own"]].sum(); print(A.xs(NC, level=1), A.Goals.groupby(level=0).rank(ascending=False).xs(NC, level=1).to_dict()); print({q: (len(c), c[16], c[-1]) for q, c in CU.items()})
    for f, n in ((ranks, "nec_style_ranks"), (tilt, "eredivisie_field_tilt"), (zones, "nec_zones_vs_league"), (xg, "eredivisie_xg_for_against"), (race, "nec_points_race")): (not ONLY or n in ONLY) and render_all(f, "section3_" + n, sys.argv[1], themes=sys.argv[2:], dpi=200)
