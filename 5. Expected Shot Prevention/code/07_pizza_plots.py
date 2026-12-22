"""xPrevention 1.2 step 7: pizza plots -> Pizza plots/<Version>/<Theme>/xprevention_pizza_<version>_<keeper>_<theme>.png

Two versions:
  Against average      quality: xShots prevented per 90 above an average keeper
  Against replacement  value: total xShots prevented above a stand-in keeper, so minutes count

Who: keepers with minutes in 2026/27 and in at least one earlier Eredivisie season since 2016/17.
What: whole Eredivisie record since 2016/17. Slices are percentiles against every Eredivisie keeper with 1,800+ minutes in that period.
  slices  xShots prevented above expected per 90, one per type of ball
  centre  the same for the total (half circle, crosses on the left, clockwise)
  text    the values, and balls taken divided by what an average keeper takes on the same balls

  python 07_pizza_plots.py [keeper slug ...] [--average | --replacement] [--fog] | --list
"""
from __future__ import annotations

import re
import sys
import unicodedata
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
from functools import reduce
from pathlib import Path
from wa_all import render_all
from wa_providers import draw_provider_credit

ROOT = Path(__file__).resolve().parent
D, OUT = ROOT / "data", ROOT / "Pizza plots"
NOW, POOL = "2026-2027", 1800
CATS = {"total": "Total", "crosses": "Crosses", "set_pieces": "Set pieces", "through_balls": "Through balls",
        "deep_forward_balls": "Deep forward\nballs", "ground_and_loose": "Other and\nloose balls"}
SHORT = {"Feyenoord Rotterdam": "Feyenoord", "PSV Eindhoven": "PSV", "AFC Ajax": "Ajax", "Excelsior Rotterdam": "Excelsior",
         "Telstar 1963": "Telstar"}

mins = pd.read_parquet(D / "gk_minutes.parquet")
mins = mins[mins.minutes > 0].sort_values("match_id")
both = mins.drop_duplicates(["match_id", "team_id"])
TEAM = {t: next(iter(reduce(lambda a, b: a & b, (set(m.split("_", 1)[1].split(" - ")) for m in g.match_id)))) for t, g in both.groupby("team_id")}

t = pd.read_csv(D / "xprevention_career.csv")
t["ratio"] = t.taken / t.exp_taken - 1
pool = t[t.minutes >= POOL]
N_POOL = pool.gk_id.nunique()
ns = mins.groupby("player_id").season.nunique()
now = mins[mins.season == NOW].groupby("player_id").agg(team=("team_id", "last"), name=("name", "last"))
WHO = now[ns.reindex(now.index) >= 2].copy()
slug = lambda n: re.sub(r"[^a-z]+", "_", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).strip("_")
WHO["slug"] = WHO.name.map(slug)
assert WHO.slug.is_unique


num = lambda v, n: f"{v:+.{n}f}" if round(v, n) != 0 else f"{0:.{n}f}"


def pct(col, cat, v, me):
    """share of the other pool keepers beaten, ties count half"""
    x = pool[(pool.category == cat) & (pool.gk_id != me)][col]
    return 100 * ((x < v).mean() + .5 * (x == v).mean())


def yty():
    """does shots prevented repeat from year to year, per category?"""
    s = pd.read_csv(D / "xprevention_season.csv")
    s = s[s.minutes >= 900].assign(yr=lambda x: x.season.str[:4].astype(int))
    m = s.merge(s.assign(yr=s.yr + 1), on=["gk_id", "category", "yr"], suffixes=("", "_p"))
    return m.groupby("category")[["above_p90", "above_p90_p"]].apply(lambda x: x.corr().iloc[0, 1])


RA = yty()


def build_for(gid, version):
    avg = version == "average"
    col = "above_p90" if avg else "repl"
    k = WHO.loc[gid]
    me = t[t.gk_id == gid].set_index("category")
    text = lambda c: (f"{num(me.above_p90[c], 2)} per 90", f"{num(me.ratio[c] * 100, 0)}% balls taken") if avg \
        else (f"{num(me.repl[c], 1)} shots", f"{num(me.repl_p90[c], 2)} per 90")
    rows = [(c, pct(col, c, me[col][c], gid), *text(c), RA[c]) for c in CATS if c != "total"]
    total = pct(col, "total", me[col]["total"], gid)

    def build(s):
        W, H = 11.0, 8.7
        fig, ax, fx, fy = s.setup_figure(W, H)
        club = SHORT.get(TEAM[k.team], TEAM[k.team])
        s.draw_masthead(fig, ax, fx, fy, f"{club} | xPrevention against {version}", k["name"],
                        f"{ns[gid]} Eredivisie seasons since 2016/17, {me.minutes['total']:,.0f} minutes")
        s.draw_footer(fig, ax, fx, fy, "")
        draw_provider_credit(ax, fx, fy, s, ["opta"])
        put = lambda x, y, txt, **a: ax.text(fx(x), fy(y), txt, transform=ax.transAxes, **({"family": s.SANS, "va": "center", "color": s.MUTED, "fontsize": 8.4} | a))
        put(1.9, .30, "Model: Waltzing Analytics xPrevention 1.2", fontsize=7.4)
        size, base = 7.7, 2.1                         # half circle: only the upper half of the polar is used
        a = fig.add_axes([fx((W - size) / 2), fy(base - size / 2), fx(size), fy(size)], projection="polar")
        a.set_facecolor("none"); a.set_theta_zero_location("N"); a.set_theta_direction(-1)
        n, hole = len(rows), 46
        w = np.pi / n
        a.set_ylim(0, 100 + hole); a.set_axis_off()
        th = np.linspace(-np.pi / 2, np.pi / 2, 400)
        for i, (c, p, line1, line2, rel) in enumerate(rows):
            x = -np.pi / 2 + (i + .5) * w                 # crosses on the left, clockwise
            a.bar(x, 100, w, bottom=hole, color=s.HAIR, alpha=.25, edgecolor=s.CANVAS, lw=2, zorder=0)
            a.bar(x, max(p, 1), w, bottom=hole, color=s.CORAL, alpha=1 if rel >= .35 else .42, edgecolor=s.CANVAS, lw=2, zorder=2)
            a.text(x, hole + min(max(p, 8), 92), f"{p:.0f}", ha="center", va="center", fontsize=13, family=s.SANS, color=s.INK, zorder=5,
                   bbox=dict(boxstyle="round,pad=.3", facecolor=s.CANVAS, edgecolor=s.CORAL, lw=1.3))
            side = 0 if abs(x) < .1 else np.sign(x)
            put_l = lambda dy, txt, **k_: a.annotate(txt, (x, hole + 100), xytext=(side * 17, dy), textcoords="offset points", va="center",
                                                    ha={0: "center", 1: "left", -1: "right"}[side], family=s.SANS, annotation_clip=False, **k_)
            top = 47 if side == 0 else 34 if abs(x) < 1 else 30
            q = put_l(top, CATS[c].replace("\n", " ") if abs(x) < 1 else CATS[c], fontsize=11, color=s.INK, linespacing=1.15)
            q.set_path_effects([pe.withStroke(linewidth=.5, foreground=s.INK)])
            top -= 7 * ("\n" in CATS[c] and abs(x) >= 1)
            put_l(top - 16, line1, fontsize=9.2, color=s.INK)
            put_l(top - 29, line2, fontsize=9.2, color=s.MUTED)
        for r in (25, 50, 75, 100):
            a.plot(th, np.full(400, r + hole), color=s.MUTED, alpha=1 if r in (50, 100) else .5, lw=.9, ls="-" if r == 100 else (0, (3, 3)), zorder=3)
        # total in the centre
        for dy, txt, f, col in ((68, "Total", 11, s.MUTED), (42, f"{total:.0f}", 34, s.INK), (17, text("total")[0], 9.2, s.INK),
                                (4, text("total")[1], 8.2, s.MUTED)):
            a.annotate(txt, (0, 0), xytext=(0, dy), textcoords="offset points", ha="center", va="center", fontsize=f, color=col,
                       family=s.SERIF if f > 30 and hasattr(s, "SERIF") else s.SANS, zorder=6)
        if avg:
            put(.6, 1.5, "Slices and centre: percentile for xShots prevented above an average keeper, per 90.", color=s.INK, fontsize=9)
            put(.6, 1.24, f"Compared with Eredivisie keepers with {POOL:,}+ minutes since 2016/17 ({N_POOL}). Balls taken: against an average keeper on the same balls.")
        else:
            put(.6, 1.5, "Slices and centre: percentile for total xShots prevented above a replacement keeper since 2016/17. More minutes, more value.", color=s.INK, fontsize=9)
            put(.6, 1.24, f"Compared with Eredivisie keepers with {POOL:,}+ minutes ({N_POOL}). Replacement: stand-ins with under 900 minutes for their club in a season.")
        put(.6, 1.02, "Faded slices barely repeat from year to year: they describe what happened, they do not rate the keeper.")
        if me.minutes["total"] < POOL:
            put(.6, .8, f"Small sample: fewer than {POOL:,} minutes.", color=s.INK)
        return fig
    return build


if __name__ == "__main__":
    pick = [x for x in sys.argv[1:] if not x.startswith("--")] or list(WHO.slug)
    if "--list" in sys.argv:
        print("\n".join(WHO.slug)); sys.exit()
    versions = [v for v in ("average", "replacement") if f"--{v}" in sys.argv] or ["average", "replacement"]
    for gid, k in WHO[WHO.slug.isin(pick)].iterrows():
        for v in versions:
            render_all(build_for(gid, v), f"xprevention_pizza_{v}_{k.slug}", OUT / f"Against {v}", themes=["Fog"] if "--fog" in sys.argv else None)
        print("rendered", k.slug, flush=True)
