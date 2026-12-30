"""Scatter and top-15 bars of similarity to NEC 2025-2027. python nec_visuals.py <out_dir> <Theme> ..."""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle
from wa_all import render_all, second_color
from wa_providers import draw_data_footer
from nec_similarity import *
from style_pizza import mix
yr = lambda x: f"20{x[:2]}/{x[3:]}"; bold = lambda s, z=.45, halo=True: ([pe.withStroke(linewidth=3, foreground=s.CANVAS)] if halo else []) + [pe.withStroke(linewidth=z, foreground=s.INK)]
FIX = {"Feyenoord Rotterdam": "Feyenoord", "FC Twente Enschede": "FC Twente", "SV Werder Bremen": "Werder Bremen", "SpVgg Greuther Fürth": "Greuther Fürth", "FC St Pauli": "FC St. Pauli", "SC Paderborn 07": "SC Paderborn", "AZ Alkmaar": "AZ"}
nm = lambda k: FIX.get(k[2], k[2].replace("1 FC", "1. FC")) + " " + yr(k[1]); second = lambda s: s.POS_COLOR["DEF"] if s.CORAL != s.BRAND_CORAL else second_color(s)
FT = "2. Bundesliga 2021/22 to 2026/27, Eredivisie 2025/26 and 2026/27"
def head(s, w, h, eye, title, l1, l2):
    fig, ax, fx, fy = s.setup_figure(w, h); s.draw_masthead(fig, ax, fx, fy, eye, title, l1); ax.text(fx(.5), 1 - fy(1.53), l2, transform=ax.transAxes, va="center", fontsize=10, color=s.MUTED2, family=s.SANS)
    s.draw_footer(fig, ax, fx, fy, ""); draw_data_footer(ax, fx, fy, s, ["impect"], FT, int(N_MATCH)); return fig, ax, fx, fy
def legend(s, ax, fx, fy, y, items, x=.55):
    for n, c in items: ax.plot([fx(x + .06)], [fy(y)], "o", ms=9, color=c, transform=ax.transAxes); ax.text(fx(x + .24), fy(y), n, transform=ax.transAxes, va="center", fontsize=10.5, color=s.INK, family=s.SANS); x += .62 + .083 * len(n)
def scatter(s):
    w, h = 10.2, 10.6; fig, ax, fx, fy = head(s, w, h, "Style similarity  |  Titz and Schreuder", "Similarity to NEC 2025 to 2027", "Similarity in playing style to Dick Schreuder's NEC, with and without the ball. Each dot = one team in one season.", "Similarity = 100% minus the average gap in league percentile. NEC = average of both seasons. Dashed lines = average of other teams.")
    grey = mix(s.CANVAS, s.INK, .36); c2 = second(s); legend(s, ax, fx, fy, h - 2.05, [("Christian Titz", s.CORAL), ("Dick Schreuder", c2), ("Other teams", grey)], 1.15)
    a = fig.add_axes([1.15 / w, 1.4 / h, 8.55 / w, 6.8 / h]); a.set_facecolor(s.CANVAS); a.set_xlim(40, 100); a.set_ylim(10, 100)
    for sp in a.spines.values(): sp.set_visible(False)
    tx, ty = range(40, 101, 10), range(20, 101, 20); a.set_xticks(tx); a.set_yticks(ty); a.set_xticklabels([f"{t}%" for t in tx]); a.set_yticklabels([f"{t}%" for t in ty]); a.tick_params(length=0, labelsize=9.5, colors=s.MUTED2); a.grid(color=s.HAIR, lw=.7); a.set_axisbelow(True)
    for t in a.get_xticklabels() + a.get_yticklabels(): t.set_family(s.SANS)
    a.set_xlabel("Similarity in possession (14 metrics)", fontsize=11, color=s.INK, family=s.SANS, labelpad=8); a.set_ylabel("Similarity out of possession (7 metrics)", fontsize=11, color=s.INK, family=s.SANS, labelpad=8)
    a.axvline(REST["in"].mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7, zorder=2); a.axhline(REST["out"].mean(), color=s.INK, lw=1, ls=(0, (4, 3)), alpha=.7, zorder=2)
    a.scatter(REST["in"], REST["out"], s=62, color=grey, edgecolors=s.CANVAS, lw=.8, zorder=3); a.scatter(SIM.loc[TK, "in"], SIM.loc[TK, "out"], s=190, color=s.CORAL, edgecolors=s.CANVAS, lw=1.3, zorder=5); a.scatter(SIM.loc[NK[:1], "in"], SIM.loc[NK[:1], "out"], s=230, color=c2, edgecolors=s.CANVAS, lw=1.3, zorder=5)
    L = [(k, ("Hannover 96 " if "Hann" in k[2] else "Magdeburg ") + yr(k[1])) for k in TK] + [(NK[0], "NEC 2025/26, 2026/27")]; b = []
    for (k, l), (ha, dx, dy) in zip(L, OFF): t = a.annotate(l, (SIM.loc[k, "in"], SIM.loc[k, "out"]), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=11, color=s.INK, family=s.SANS, zorder=7); t.set_path_effects(bold(s)); b.append(t)
    if "Navy" in sys.argv:
        fig.canvas.draw(); q = [t.get_window_extent() for t in b]; xy = a.transData.transform(SIM[["in", "out"]].to_numpy()); print("dots under labels", [int(((xy[:, 0] > z.x0 + 2) & (xy[:, 0] < z.x1) & (xy[:, 1] > z.y0) & (xy[:, 1] < z.y1)).sum()) for z in q], "outside axes", int(((SIM["in"] < 40) | (SIM["out"] < 10)).sum()))
    return fig
OFF = [("left", 11, 10), ("left", 12, 0), ("left", 12, 0), ("right", -4, 15), ("right", -12, 7)]
def bars(s):
    n = 15; w, h = 10.2, 10.6; fig, ax, fx, fy = head(s, w, h, "Style similarity  |  Dick Schreuder", "Teams most similar to NEC 2025 to 2027", f"Top {n} of {len(OTHER)} team seasons in the 2. Bundesliga and Eredivisie by similarity in playing style (25 metrics).", "Similarity = 100% minus the average gap in league percentile. NEC = average of 2025/26 and 2026/27.")
    C = {B: s.CORAL, E: second(s)}; legend(s, ax, fx, fy, h - 2.05, list(C.items())); x0, full = 3.35, 5.7; txt = lambda x, y, t, **k: ax.text(fx(x), fy(y), t, transform=ax.transAxes, va="center", family=s.SANS, color=s.INK, **k)
    for i, (k, v) in enumerate(OTHER["all"].head(n).items()):
        y = h - 2.62 - i * .455; txt(.72, y, str(i + 1), fontsize=10.5, ha="center"); txt(1.0, y, nm(k), fontsize=10.8)
        ax.add_patch(Rectangle((fx(x0), fy(y - .155)), fx(full), fy(.31), transform=ax.transAxes, lw=0, color=mix(s.CANVAS, s.INK, .08))); ax.add_patch(Rectangle((fx(x0), fy(y - .155)), fx(full * v / 100), fy(.31), transform=ax.transAxes, lw=0, color=C[k[0]]))
        txt(x0 + full + .12, y, f"{v:.1f}%", fontsize=10.8).set_path_effects(bold(s, halo=False))
    m = x0 + full * REST["all"].mean() / 100; ax.plot([fx(m)] * 2, [fy(h - 2.4), fy(h - 2.85 - 14 * .455)], color=s.INK, lw=1.1, ls=(0, (4, 3)), transform=ax.transAxes, zorder=6); ax.text(fx(m), fy(h - 3.02 - 14 * .455), f"Average team {REST['all'].mean():.0f}%", transform=ax.transAxes, ha="center", va="center", fontsize=9.5, color=s.MUTED2, family=s.SANS)
    return fig
if __name__ == "__main__":
    for f, n in ((scatter, "similarity_to_nec_2025-2027_scatter"), (bars, "similarity_to_nec_2025-2027_top15")): render_all(f, n, sys.argv[1], themes=sys.argv[2:], dpi=200)
