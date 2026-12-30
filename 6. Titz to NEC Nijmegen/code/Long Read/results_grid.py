"""All 136 league matches under Titz, one block per match (IMPECT only)."""
from maps2 import *
QS = [("1 FC Magdeburg", "22-23", "Magdeburg 2022/23"), ("1 FC Magdeburg", "23-24", "Magdeburg 2023/24"), ("1 FC Magdeburg", "24-25", "Magdeburg 2024/25"), ("Hannover 96", "25-26", "Hannover 2025/26")]
def grid(s):
    w, h = 10.2, 7.3; fig, ax, fx, fy = hd(s, w, h, "Who is Christian Titz?", "Titz's 136 matches in the 2. Bundesliga", "Every block = one league match, from the first round on the left to the last on the right.", "High = win, middle = draw, low = defeat.", "2. Bundesliga 2022/23 to 2025/26", 136); c2, g = second(s), mix(s.CANVAS, s.INK, .45); legend(s, ax, fx, fy, h - 2.05, [("Win", s.CORAL), ("Draw", g), ("Defeat", c2)]); T = ax.transAxes; st = 9.1 / 34
    for i, (t, q, l) in enumerate(QS):
        d = DT[(DT.Team == t) & (DT.season == q)].sort_values("date"); y = h - 3.2 - i * .98; n = d.Points.value_counts(); bold(tx(ax, s, fx(.55), fy(y + .33), l, 11.5), s); tx(ax, s, fx(9.65), fy(y + .33), f"{n[3]} wins  |  {n[1]} draws  |  {n[0]} defeats", 10.3, ha="right")
        for k, p in enumerate(d.Points): ax.add_patch(Rectangle((fx(.55 + k * st), fy(y - .16 + {3: .13, 1: 0, 0: -.13}[p])), fx(st - .045), fy(.26), transform=T, lw=0, color={3: s.CORAL, 1: g, 0: c2}[p]))
    return fig
if __name__ == "__main__": render_all(grid, "titz_results_grid", sys.argv[1], themes=sys.argv[2:], dpi=200); sys.stdout.flush(); os._exit(0)
