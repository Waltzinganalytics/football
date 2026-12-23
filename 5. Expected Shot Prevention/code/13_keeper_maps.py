"""xPrevention 1.2 step 13: five extra goalkeeper visuals -> Visuals/<Theme>/

45_eight_keepers      the four highest and four lowest keepers of 2025/26, every ball they took
46_crosses_taken      the crosses taken by the top two of 2025/26, from cross to catch
47_deep_balls_taken   the same two keepers, deep forward balls
48_more_or_fewer      two careers: balls taken compared with an average keeper, by zone
49_how_far_they_come  distance to goal of every ball taken, per keeper

    python3 13_keeper_maps.py [name ...] [--themes Navy,Fog]
"""
import glob
import importlib
import sys
from functools import lru_cache
import numpy as np
import pandas as pd
import yaml
from matplotlib.colors import LinearSegmentedColormap

x12 = importlib.import_module("12_extra_article_visuals")
il, b, D, bold, writer = x12.il, x12.b, x12.D, x12.bold, x12.writer
S, SEASON, TOP2 = "2025-2026", "Eredivisie 2025/26", ("M. Branderhorst", "E. Vaessen")
SCORED = "Only balls the model can score, so very unusual ones are left out."
CFG = next(c for c in (yaml.safe_load(open(f)) for f in sorted(glob.glob("config/*.yaml"))) if "overlap" in c)["overlap"]


@lru_cache
def scored():
    d = il.balls()
    return d[d.e.between(CFG["min_propensity"], CFG["max_propensity"])]


@lru_cache
def season():
    q = pd.read_csv(D / "gk_season.csv")
    q = q[(q.season == S) & q.qualified].sort_values("pae_shrunk", ascending=False)
    n = scored()[(scored().season == S) & (scored().took == 1)].groupby("gk_id").size()
    assert (n.reindex(q.player_id).values == q.taken.values).all()       # same balls as the scores
    return q


def eight(s):
    q = season(); d = scored()[(scored().season == S) & (scored().took == 1)]
    W, H, w = 12.0, 8.45, 2.55
    fig, ax, fx, fy = b.frame(s, f"{SEASON} | Goalkeepers, 900+ minutes", "Eight keepers, eight maps", "Every ball taken, sized by the shots prevented", W, H,
                              [b.WIN, "Score: shots prevented per 90 above an average keeper, adjusted for how certain it is. " + SCORED])
    for r, (g, l, c) in enumerate(((q.head(4), "Four highest scores", s.CORAL), (q.tail(4), "Four lowest scores", s.INK))):
        y = 4.2 - r * 2.7
        for i, k in enumerate(g.itertuples()):
            x0 = .6 + i * (w + .2); T = writer(ax, fx, fy, s, x0)
            a, p, h = il.pitch(fig, s, fx, fy, x0, y, w, 58, lw=.8)
            m = d[d.gk_id == k.player_id]
            p.scatter(m.ax, m.ay, ax=a, s=5 + 300 * m.prevented.clip(lower=0), color=c, alpha=.62, edgecolor=s.CANVAS, linewidth=.4, zorder=4)
            bold(T(.05, y + h + .24, k.name, fontsize=11.2), .5)
            T(.05, y + h + .07, f"{k.taken} balls in {k.minutes:,.0f} minutes", fontsize=8.6, color=s.MUTED)
            T(w - .05, y + h + .1, f"{k.pae_shrunk:+.2f}", fontsize=16, family=s.SERIF, color=c, ha="right")
        bold(writer(ax, fx, fy, s)(.65, y + h + .58, l, fontsize=11, color=c), .4)
    return fig


def two(fam, noun, title, sub, lo, H, note):
    def build(s):
        W, w = 11.0, 4.6
        fig, ax, fx, fy = b.frame(s, SEASON, title, sub, W, H, [b.WIN, note + " " + SCORED])
        for i, n in enumerate(TOP2):
            d = scored(); d = d[(d.season == S) & (d.gk_name == n) & (d.family == fam)]; m = d[d.took == 1]
            x0 = .6 + i * 5.2; T = writer(ax, fx, fy, s, x0); y = 2.35
            a, p, h = il.pitch(fig, s, fx, fy, x0, y, w, lo)
            p.lines(m.o_x, m.y, m.ax, m.ay, ax=a, color=s.MUTED, lw=1, alpha=.55, zorder=2)
            p.scatter(m.o_x, m.y, ax=a, s=16, color=s.INK, alpha=.85, zorder=3)
            p.scatter(m.ax, m.ay, ax=a, s=25 + 560 * m.prevented.clip(lower=0), color=s.CORAL, alpha=.85, edgecolor=s.CANVAS, linewidth=.7, zorder=5)
            bold(T(.06, y + h + .14, n, fontsize=14), .6)
            T(.06, 1.5, f"{len(m)}", fontsize=38, family=s.SERIF, color=s.CORAL)
            T(.3 + .32 * len(str(len(m))), 1.78, f"{noun} taken", fontsize=10.6)
            T(.3 + .32 * len(str(len(m))), 1.53, f"{d.e.sum():.0f} expected from an average keeper", fontsize=10.6, color=s.MUTED)
        return fig
    return build


def zones(s):
    from matplotlib.colors import to_rgb
    W, H, w = 11.0, 8.35, 4.6
    fig, ax, fx, fy = b.frame(s, "Eredivisie 2016/17 to 2026/27", "Who comes more, and who stays", "Balls taken compared with an average keeper facing the same balls", W, H,
                              ["Zones: where the opponent played the ball. The bottom row is every ball from beyond the halfway line. The keeper defends the goal at the top.",
                               "Example: +20% means 12 balls taken where an average keeper would have taken 10. " + SCORED])
    xe, ye = np.array([0, 50, 66.7, 83, 100.1]), np.array([0, 21.1, 78.9, 100.1]); xp = np.array([33.3, 50, 66.7, 83, 100])
    up = LinearSegmentedColormap.from_list("u", [s.CANVAS, s.CORAL]); dn = LinearSegmentedColormap.from_list("d", [s.CANVAS, s.MUTED])
    for i, n in enumerate(("E. Vaessen", "W. Benítez")):
        d = scored(); d = d[d.gk_name == n]; assert d.gk_id.nunique() == 1
        x0 = .6 + i * 5.2; T = writer(ax, fx, fy, s, x0); y = 1.45
        a, p, h = il.pitch(fig, s, fx, fy, x0, y, w, 33.3)
        z = d.groupby([pd.cut(d.o_x, xe, labels=False, right=False), pd.cut(d.y, ye, labels=False, right=False)]).agg(t=("took", "sum"), e=("e", "sum"))
        assert len(z) == 12 and z.t.sum() == d.took.sum()
        for (u, v), r in z.iterrows():
            u, v = int(u), int(v); q = r.t / r.e - 1; c = (up if q > 0 else dn)(min(abs(q) / .5, 1) * .9)
            a.fill_between([ye[v], min(ye[v + 1], 100)], xp[u], xp[u + 1], color=c, lw=0, zorder=0)
            a.text((ye[v] + min(ye[v + 1], 100)) / 2, (xp[u] + xp[u + 1]) / 2, f"{q:+.0%}" if abs(q) >= .005 else "0%", ha="center", va="center",
                   fontsize=13, family=s.SANS, color=b.readable(s, c), zorder=6)
        t, e = d.took.sum(), d.e.sum()
        bold(T(.06, y + h + .36, n, fontsize=14), .6)
        T(.06, y + h + .13, f"{t:,} balls taken, {e:,.0f} expected ({t / e - 1:+.0%})", color=s.MUTED)
    return fig


def distance(s):
    q = season(); d = scored()[(scored().season == S) & (scored().took == 1)]
    d = d.assign(m=np.hypot((100 - d.ax) * 1.05, (d.ay - 50) * .68)); assert d.m.notna().all()
    g = d.groupby("gk_id").m; q = q.assign(med=g.median().reindex(q.player_id).values).sort_values("med", ascending=False)
    allm = d[d.gk_id.isin(q.player_id)].m.median()
    W, H = 11.0, 11.0; y0, h = 1.75, H - 1.75 - 2.05
    fig, ax, fx, fy = b.frame(s, f"{SEASON} | Goalkeepers, 900+ minutes", "How far do they come?", "Distance to the middle of the goal for every ball taken, in metres", W, H,
                              ["Small dots: every ball taken. Large dot: the middle value, so half of the balls were closer to goal and half further away.",
                               "Highlighted: the five keepers who acted furthest from goal. Three balls from further than 45 metres are not drawn. " + SCORED])
    a = b.panel(fig, s, fx, fy, 2.4, y0, 7.6, h)
    rng = np.random.default_rng(1)
    for i, k in enumerate(q.itertuples()):
        y = len(q) - 1 - i; m = g.get_group(k.player_id); c = s.CORAL if i < 5 else s.INK
        a.scatter(m, y + rng.uniform(-.2, .2, len(m)), s=12, color=c if i < 5 else s.MUTED, alpha=.5, lw=0, zorder=3)
        a.scatter(k.med, y, s=125, color=c, edgecolor=s.CANVAS, lw=1.3, zorder=5)
        ax.text(fx(2.25), fy(y0 + (y + .6) / (len(q) + .2) * h), k.name, transform=ax.transAxes, ha="right", va="center", fontsize=10, color=s.INK, family=s.SANS)
        ax.text(fx(10.4), fy(y0 + (y + .6) / (len(q) + .2) * h), f"{k.med:.1f}", transform=ax.transAxes, ha="right", va="center", fontsize=10.4, color=c, family=s.SANS)
    a.axvline(allm, color=s.MUTED, ls=(0, (3, 3)), lw=1, zorder=2)
    a.text(allm + .3, len(q) - .28, f"all keepers {allm:.1f}", fontsize=8.6, color=s.MUTED, family=s.SANS, va="center")
    ax.text(fx(10.4), fy(y0 + h + .1), "middle value", transform=ax.transAxes, ha="right", fontsize=8.6, color=s.MUTED, family=s.SANS)
    a.set_ylim(-.6, len(q) - .4); a.set_xlim(0, 45); a.set_yticks([]); a.set_xticks(range(0, 46, 5))
    assert (d[d.gk_id.isin(q.player_id)].m > 45).sum() == 3
    a.set_xlabel("Metres from goal", color=s.MUTED, fontsize=9.4, family=s.SANS)
    return fig


CHARTS = {"45_eight_keepers": eight,
          "46_crosses_taken": two("crosses", "crosses", "Two keepers and their crosses", "Every open-play cross taken, from the cross to where the keeper took it", 58, 7.35,
                                  "The larger the dot at the keeper's end, the more shots prevented."),
          "47_deep_balls_taken": two("deep_forward_balls", "deep forward balls", "Two keepers and their deep forward balls", "Every deep forward ball taken, from the pass to where the keeper took it", -1.5, 11.6,
                                     "The larger the dot at the keeper's end, the more shots prevented."),
          "48_more_or_fewer": zones, "49_how_far_they_come": distance}
if __name__ == "__main__":
    a = sys.argv[1:]; themes = a.pop(a.index("--themes") + 1).split(",") if "--themes" in a else None
    for n in [q for q in a if not q.startswith("--")] or list(CHARTS):
        b.render_all(CHARTS[n], n, b.OUT, themes=themes); print("rendered", n, flush=True)
