"""Article visuals Titz to NEC. python article_visuals.py <out_dir> <Theme> ..."""
from nec_visuals import *
from pathlib import Path
import nec_visuals as nv
P = pd.read_parquet(Path(__file__).parent.parent / "Article/perf.parquet"); P["at_home"] = P.home == P.Team
G = R[ALL].copy(); G["PPDA"] = D.groupby(K)["PPDA"].mean().groupby(level=[0, 1]).rank(ascending=False, pct=True) * 100
NAME = {"Set Piece": "Set-piece restarts taken", "Crossing": "Crosses", "Def action height": "Height of defending", "Verticality": "Share of passes forward", "High Press": "Defending in the final third", "Tempo": "Speed of attacks upfield", "Def line height": "Height of the centre-backs", "Counterpress": "Balls won back in 5 seconds", "Counters": "Counters from own half", "Aerial share": "Aerial duels won", "Field Tilt": "Field tilt", "GK height": "Height of the goalkeeper", "Wing play": "Wing play", "Long balls": "Long balls", "PPDA": "Pressing intensity (PPDA)", "Possession": "Possession", "Box entries": "Box entries", "Progressive passes": "Progressive passes", "Progressive carries": "Progressive carries", "GK Build Up": "Goalkeeper share of passes", "Passes per possession": "Passes per possession", "Low Block": "Defending in the own third", "Pass completion": "Pass completion", "Deep circulation": "Passes in the own third", "Switches": "Switches of play"}
TT = G.loc[TK]; GAP = pd.DataFrame(dict(nec=G.loc[NK].mean(), titz=TT.mean(), lo=TT.min(), hi=TT.max())); GAP["gap"] = GAP.titz - GAP.nec; GAP = GAP.sort_values("gap", ascending=False)
def gap(s):
    w, h = 10.2, 13.2; fig, ax, fx, fy = head(s, w, h, "Playing style  |  Titz and Schreuder", "Where Titz differs from Schreuder", "League percentile per style metric. Titz = average of Magdeburg 2022/23 to 2024/25 and Hannover 96 2025/26.", "NEC = average of 2025/26 and 2026/27. Band = lowest to highest Titz season. Sorted by the difference.")
    c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("Christian Titz", s.CORAL), ("Dick Schreuder, NEC", c2)]); x0, full, st = 3.35, 5.6, .375; X = lambda v: fx(x0 + full * v / 100); T = ax.transAxes; top = h - 2.9; n = len(GAP)
    for v in range(0, 101, 25): ax.plot([X(v)] * 2, [fy(top + .2), fy(top - (n - 1) * st - .2)], color=s.HAIR, lw=.8, transform=T, zorder=1); ax.text(X(v), fy(top + .33), str(v), transform=T, ha="center", va="center", fontsize=9.5, color=s.MUTED2, family=s.SANS)
    ax.text(fx(9.65), fy(top + .33), "Gap", transform=T, ha="right", va="center", fontsize=9.5, color=s.MUTED2, family=s.SANS)
    for i, (m, r) in enumerate(GAP.iterrows()):
        y = top - i * st; ax.text(fx(.55), fy(y), NAME[m], transform=T, va="center", fontsize=10.8, color=s.INK, family=s.SANS)
        ax.add_patch(Rectangle((X(r.lo), fy(y - .09)), X(r.hi) - X(r.lo), fy(.18), transform=T, lw=0, color=mix(s.CANVAS, s.CORAL, .32), zorder=2)); ax.plot([X(r.nec), X(r.titz)], [fy(y)] * 2, color=s.INK, lw=1.2, alpha=.65, transform=T, zorder=3)
        ax.plot([X(r.nec)], [fy(y)], "o", ms=10, color=c2, mec=s.CANVAS, mew=1, transform=T, zorder=5); ax.plot([X(r.titz)], [fy(y)], "o", ms=10, color=s.CORAL, mec=s.CANVAS, mew=1, transform=T, zorder=6)
        ax.text(fx(9.65), fy(y), f"{r.gap:+.0f}".replace("-", "−"), transform=T, ha="right", va="center", fontsize=10.8, color=s.INK, family=s.SANS)
    return fig
def pair(s, rows, eye, title, l1, l2, leg, mx, fmt, ft, nm_):
    w, h = 10.2, 2.55 + len(rows) * .98 + 1.0; old = nv.FT, nv.N_MATCH; nv.FT, nv.N_MATCH = ft, nm_; fig, ax, fx, fy = head(s, w, h, eye, title, l1, l2); nv.FT, nv.N_MATCH = old; c = (s.CORAL, second(s)); legend(s, ax, fx, fy, h - 2.05, list(zip(leg, c))); T = ax.transAxes; x0, full = 3.0, 4.9
    for i, (n, a, b, e) in enumerate(rows):
        y = h - 2.85 - i * .98; ax.text(fx(.55), fy(y), n, transform=T, va="center", fontsize=11.5, color=s.INK, family=s.SANS)
        for v, dy, col in ((a, .19, c[0]), (b, -.19, c[1])): ax.add_patch(Rectangle((fx(x0), fy(y + dy - .16)), fx(full * v / mx), fy(.32), transform=T, lw=0, color=col)); ax.text(fx(x0 + full * v / mx + .1), fy(y + dy), fmt.format(v), transform=T, va="center", fontsize=10.8, color=s.INK, family=s.SANS)
        if e: ax.text(fx(9.65), fy(y), e, transform=T, ha="right", va="center", fontsize=11.5, color=s.INK, family=s.SANS)
    return fig
short = lambda k: {"H": "Hannover 96 ", "1": "Magdeburg ", "N": "NEC "}[k[2][0]] + yr(k[1])
def cut(k): return P[(P.season == k[1]) & (P.Team == k[2])]
REC = [(short(k), cut(k).Goals.sum(), cut(k)["Goals against"].sum(), f"{cut(k).Points.sum()} points") for k in TK]
HA = [(short(k), cut(k)[cut(k).at_home].Points.mean(), cut(k)[~cut(k).at_home].Points.mean(), "") for k in NK + TK]
record = lambda s: pair(s, REC, "Christian Titz  |  2. Bundesliga", "Goals scored and conceded under Titz", "Goals scored and conceded in the four full 2. Bundesliga seasons under Christian Titz.", "34 matches per season. Own goals included.", ("Scored", "Conceded"), 70, "{:.0f}", "2. Bundesliga 2022/23 to 2025/26", 136)
homeaway = lambda s: pair(s, HA, "Results  |  Home and away", "Points per match at home and away", "Points per league match, home and away, for Schreuder's NEC and the four full 2. Bundesliga seasons under Titz.", "NEC 2026/27 = 17 matches, 9 at home and 8 away. Other seasons = 34 matches.", ("Home", "Away"), 2.2, "{:.2f}", "2. Bundesliga 2022/23 to 2025/26, Eredivisie 2025/26 and 2026/27", 187)
if __name__ == "__main__":
    if "Navy" in sys.argv: print(GAP.round(1).to_string()); print(REC); print(HA)
    for f, n in ((gap, "titz_vs_schreuder_style_gap"), (record, "titz_goals_for_against"), (homeaway, "nec_titz_points_home_away")): render_all(f, n, sys.argv[1], themes=sys.argv[2:], dpi=200)
