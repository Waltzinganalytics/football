"""Section 4 visuals: who is Christian Titz. python titz.py <out> <Theme> ..."""
from legacy import *
MG, HA_ = "1 FC Magdeburg", "Hannover 96"; EY = "Who is Christian Titz?"; B2 = "2. Bundesliga"
PB = pd.read_parquet(H.parent / "Article/perf.parquet"); PB = PB[PB.league.str.contains("Bundes")]; SB = pd.read_parquet(H.parent / "Style Pizzas/style_per_match.parquet"); SB = SB[SB.league.str.contains("Bundes")]
halo = lambda s, b=.5: [pe.withStroke(linewidth=3, foreground=s.CANVAS), pe.withStroke(linewidth=b, foreground=s.INK)]
def axes(fig, s, w, h, top, xl, yl, left=1.1, wd=8.5):
    a = fig.add_axes([left / w, 1.4 / h, wd / w, (h - top - 1.4) / h]); a.set_facecolor(s.CANVAS); [v.set_visible(False) for v in a.spines.values()]; a.grid(color=s.HAIR, lw=.7); a.set_axisbelow(True); a.tick_params(length=0, labelsize=9.5, colors=s.MUTED2); a.set_xlabel(xl, fontsize=11, color=s.INK, family=s.SANS, labelpad=8); a.set_ylabel(yl, fontsize=11, color=s.INK, family=s.SANS, labelpad=8); return a
def fin(a, s): [t.set_family(s.SANS) for t in a.get_xticklabels() + a.get_yticklabels()]
# 1 career
CAR = [("2018", "Hamburger SV", "Second team, then first team from March to October. Relegated from the Bundesliga."), ("2019/20", "Rot-Weiss Essen", "Third in the Regionalliga West. The season was cut short in 2020."), ("2021 to 2025", "1. FC Magdeburg", "Champions of the 3. Liga in 2022, then 11th, 14th and 5th in the 2. Bundesliga."), ("2025 to 2026", "Hannover 96", "Fourth in 2025/26. Dismissed in September 2026, after five league matches."), ("From 2027", "NEC", "First job as a head coach outside Germany. Contract until summer 2029.")]
def career(s):
    w, h = 10.2, 7.6; fig, ax, fx, fy = s.setup_figure(w, h); s.draw_masthead(fig, ax, fx, fy, EY, "Christian Titz's career since 2018", "Clubs in senior football, with league results."); s.draw_footer(fig, ax, fx, fy, "Sources: Wikipedia, NL Times, VoetbalGelderland"); T = ax.transAxes; top, st = h - 2.25, .95
    ax.plot([fx(2.35)] * 2, [fy(top), fy(top - 4 * st)], color=s.HAIR, lw=2.5, transform=T, zorder=2)
    for i, (y, c, t) in enumerate(CAR):
        yy = top - i * st; me = i == 4; ax.plot([fx(2.35)], [fy(yy)], "o", ms=15, color=s.CORAL if me else second(s), mec=s.CANVAS, mew=2, transform=T, zorder=4); tx(ax, s, fx(2.0), fy(yy), y, 11.5, ha="right"); bold(tx(ax, s, fx(2.75), fy(yy + .14), c, 13), s); tx(ax, s, fx(2.75), fy(yy - .16), t, 10.5, s.MUTED)
    return fig
# 2 possession
SE6 = ["21-22", "22-23", "23-24", "24-25", "25-26", "26-27"]; POS = {}
for t in (MG, HA_):
    for q in SE6:
        g = SB[(SB.season == q) & (SB.Team == t)].sort_values("date")
        if len(g): POS[t, q] = (g.tail(len(g) - 5) if (t, q) == (HA_, "26-27") else g).Possession.mean()
WITH = [(MG, "22-23"), (MG, "23-24"), (MG, "24-25"), (HA_, "25-26")]
_x = SB[SB.Team.isin([MG, HA_])]; NPOS = int(_x[~_x.match_id.isin(SB[(SB.season == "26-27") & (SB.Team == HA_)].sort_values("date").head(5).match_id)].match_id.nunique())
def poss(s):
    w, h = 10.2, 8.8; fig, ax, fx, fy = hd(s, w, h, EY, "Possession with and without Titz", "Average possession per 2. Bundesliga season for 1. FC Magdeburg and Hannover 96.", "Hannover 2026/27 = the 11 matches after Titz left. Dashed line = 50%.", "2. Bundesliga 2021/22 to 2026/27", NPOS); c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("With Titz", s.CORAL), ("Without Titz", c2)]); a = axes(fig, s, w, h, 2.4, "", "Possession"); a.set_xlim(-.35, 5.75); a.set_ylim(45, 65); a.set_xticks(range(6)); a.set_xticklabels([yr(q) for q in SE6]); a.set_yticks(range(45, 66, 5)); a.set_yticklabels([f"{v}%" for v in range(45, 66, 5)]); a.axhline(50, color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7)
    for t, ls in ((MG, "-"), (HA_, "-")):
        k = [i for i, q in enumerate(SE6) if (t, q) in POS]; v = [POS[t, SE6[i]] for i in k]; a.plot(k, v, color=mix(s.CANVAS, s.INK, .45), lw=2, zorder=3)
        for i, u in zip(k, v): a.scatter([i], [u], s=210, color=s.CORAL if (t, SE6[i]) in WITH else c2, edgecolors=s.CANVAS, lw=1.5, zorder=5); a.annotate(f"{u:.0f}%", (i, u), xytext=(0, 15 if (t == MG and SE6[i] != "25-26") or (t, SE6[i]) == (HA_, "25-26") else -16), textcoords="offset points", ha="center", va="center", fontsize=11, color=s.INK, family=s.SANS, zorder=7).set_path_effects(halo(s))
        a.annotate("Magdeburg" if t == MG else "Hannover", (k[-1], v[-1]), xytext=(13, 0), textcoords="offset points", va="center", fontsize=10.8, color=s.INK, family=s.SANS, zorder=7).set_path_effects(halo(s, .3))
    fin(a, s); return fig
# 3 points race
RC = {(t, q): PB[(PB.season == q) & (PB.Team == t)].sort_values("date").Points.cumsum().tolist() for t, q in WITH}
def race4(s):
    w, h = 10.2, 9.2; fig, ax, fx, fy = hd(s, w, h, EY, "Points per season under Titz", "Cumulative 2. Bundesliga points in Titz's four full seasons.", "Number at the end = points after 34 matches.", "2. Bundesliga 2022/23 to 2025/26", 136); a = axes(fig, s, w, h, 2.1, "Matches played", "Points"); a.set_xlim(0, 45); a.set_ylim(0, 64); a.set_xticks([0, 5, 10, 15, 20, 25, 30, 34]); col = [mix(s.CANVAS, second(s), .5), mix(s.CANVAS, s.INK, .5), second(s), s.CORAL]; off = {"22-23": 6, "23-24": -6}
    for ((t, q), v), c in zip(RC.items(), col): a.plot(range(35), [0] + v, color=c, lw=3 if t == HA_ else 2.4, zorder=5 if t == HA_ else 4); a.plot([34], [v[-1]], "o", ms=9, color=c, mec=s.CANVAS, zorder=6); a.annotate(f"{v[-1]}  {'Magdeburg' if t == MG else 'Hannover'} {yr(q)}", (34, v[-1]), xytext=(11, off.get(q, 0)), textcoords="offset points", va="center", fontsize=10.8, color=s.INK, family=s.SANS, zorder=7).set_path_effects(halo(s, .4))
    fin(a, s); return fig
# 4 xG
XB = XDT[(XDT.league == B2)].rename(columns={"Team": "squadName", "f": "SHOT_XG", "a": "CONCEDED_SHOT_XG"}).assign(season=lambda d: d.season.str.replace("-", "/"), squadName=lambda d: d.squadName.replace(MG, "1. FC Magdeburg")).drop(columns=["league", "fs", "g", "m"]); me_ = ((XB.squadName == "1. FC Magdeburg") & (XB.season != "25/26")) | ((XB.squadName == "Hannover 96") & (XB.season == "25/26"))
def xgt(s):
    w, h = 10.2, 10.4; fig, ax, fx, fy = hd(s, w, h, EY, "Chances created and allowed under Titz", "Expected goals (xG) per match, for and against. Each dot = one 2. Bundesliga team in one season.", "Dashed lines = average. Bottom right = many chances created, few allowed.", "2. Bundesliga 2022/23 to 2025/26" + XC, int(PB[PB.season.isin(["22-23", "23-24", "24-25", "25-26"])].match.nunique())); g = mix(s.CANVAS, s.INK, .36); legend(s, ax, fx, fy, h - 2.05, [("Titz's teams", s.CORAL), ("Other teams", g)]); a = axes(fig, s, w, h, 2.4, "xG created per match", "xG allowed per match"); O, Y = XB[~me_], XB[me_].sort_values("season")
    a.scatter(O.SHOT_XG, O.CONCEDED_SHOT_XG, s=70, color=g, edgecolors=s.CANVAS, lw=.8, zorder=3); a.axvline(XB.SHOT_XG.mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); a.axhline(XB.CONCEDED_SHOT_XG.mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7); a.plot(Y.SHOT_XG, Y.CONCEDED_SHOT_XG, color=s.CORAL, lw=1.6, alpha=.8, zorder=4); a.scatter(Y.SHOT_XG, Y.CONCEDED_SHOT_XG, s=190, color=s.CORAL, edgecolors=s.CANVAS, lw=1.2, zorder=6)
    for r in Y.itertuples(): R_ = r.season in ("24/25",); a.annotate(f"{'Hannover' if 'Hann' in r.squadName else 'Magdeburg'} 20{r.season}", (r.SHOT_XG, r.CONCEDED_SHOT_XG), xytext=(12, 4) if R_ else {"22/23": (12, 4), "23/24": (-12, 15), "25/26": (6, -22)}[r.season], ha="left" if R_ or r.season == "22/23" else "right", textcoords="offset points", va="center", fontsize=11, color=s.INK, family=s.SANS, zorder=7).set_path_effects(halo(s))
    fin(a, s); return fig
# 5 Hannover this season
HN = PB[(PB.season == "26-27") & (PB.Team == HA_)].sort_values("date"); CL = lambda t: t.replace("1 FC ", "").replace("SV Darmstadt 98", "Darmstadt").replace("FC Energie ", "").replace("Karlsruher SC", "Karlsruhe").replace("Heidenheim 1846", "Heidenheim").replace("SpVgg Greuther ", "").replace("Eintracht ", "").replace("SG Dynamo ", "").replace("VfL ", "").replace("VfB ", "").replace("FC St", "St").replace("Hertha BSC", "Hertha").replace("Holstein ", "").replace("Braunschweig", "Braunschw.")
def end(s):
    w, h = 10.2, 8.0; fig, ax, fx, fy = hd(s, w, h, EY, "Hannover with and without Titz", "Hannover 96's league results in 2026/27. Titz was in charge for the first five matches.", "Score = Hannover's goals first. H = home, A = away.", "2. Bundesliga 2026/27", len(HN)); c2, g = second(s), mix(s.CANVAS, s.INK, .3); legend(s, ax, fx, fy, h - 2.05, [("Win", s.CORAL), ("Draw", g), ("Defeat", c2)]); T = ax.transAxes; R_ = list(HN.itertuples())
    def row(y, rs, cap):
        for i, r in enumerate(rs):
            x = .55 + i * 1.53; f = s.CORAL if r.Points == 3 else g if r.Points == 1 else c2; ax.add_patch(Rectangle((fx(x), fy(y)), fx(1.42), fy(.92), transform=T, lw=0, color=f, zorder=3)); bold(tx(ax, s, fx(x + .71), fy(y + .58), f"{r.Goals:.0f}-{r[HN.columns.get_loc('Goals against') + 1]:.0f}", 14.5, ha="center", zorder=5), s); tx(ax, s, fx(x + .71), fy(y + .24), f"{CL(r.away if r.home == HA_ else r.home)} ({'H' if r.home == HA_ else 'A'})", 8.8, ha="center", zorder=5)
        if cap: bold(tx(ax, s, fx(.55), fy(y + 1.15), cap, 11.5), s)
    p = HN.Points; row(4.25, R_[:5], f"With Titz: {p[:5].sum():.0f} points from 5 matches ({p[:5].mean():.2f} per match)"); row(2.45, R_[5:11], f"After Titz: {p[5:].sum():.0f} points from 11 matches ({p[5:].mean():.2f} per match)"); row(1.42, R_[11:], ""); return fig
ONLY = [o for o in __import__('os').environ.get('ONLY', '').split(',') if o]
if __name__ == "__main__":
    if "Navy" in sys.argv: print("matches possession", NPOS); print({k: round(v, 1) for k, v in POS.items()}); print(XB[me_].round(2)); print(XB.mean(numeric_only=True)); print(HN.Points.head(5).sum(), HN.Points.tail(11).sum())
    for f, n in ((career, "titz_career"), (poss, "possession_with_without_titz"), (race4, "titz_points_race"), (xgt, "titz_xg_for_against"), (end, "hannover_before_after")): (not ONLY or n in ONLY) and render_all(f, "section4_" + n, sys.argv[1], themes=sys.argv[2:], dpi=200)
