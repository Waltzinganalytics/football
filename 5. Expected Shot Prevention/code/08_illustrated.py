"""xPrevention 1.2 step 8: illustrated visuals, all seven themes -> Visuals/<Theme>/<name>_<theme>.png

18_one_ball_explained   one real cross, step by step
19_keeper_actions       the six actions drawn as figures, with shots prevented per 100
20_four_types_of_ball   real balls taken by keepers, per category
21_out_of_100_balls     what happens to 100 balls taken by keepers
22_where_actions_happen where on the pitch each action is made
23_keeper_territory     every ball one keeper took in a season
29_stay_or_come         the method: one cross, two decisions

    python3 08_illustrated.py [name ...] [--fog]
    python3 08_illustrated.py --territory [keeper slug ...] [--fog]     23 for each pizza-plot keeper -> Territory maps/<Theme>/
"""
from __future__ import annotations

import importlib
import sys
from functools import lru_cache
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, RegularPolygon
from mplsoccer import VerticalPitch
from scipy.ndimage import gaussian_filter

base = importlib.import_module("06_charts")
D, OUT, SPAN, LAST, F_LBL, R_LBL = base.D, base.OUT, base.SPAN, base.LAST, base.F_LBL, base.R_LBL
bold, frame, readable, render_all = base.bold, base.frame, base.readable, base.render_all
EX = dict(row=4721444, passer="K. Sildillia", keeper="M. Branderhorst")     # Fortuna Sittard v PSV, 17 January 2026; IMPECT values it alike
KEEPER = "M. Branderhorst"


@lru_cache
def balls():
    """Every opponent ball with its scores. ax, ay: where the keeper acted, in the opponent's direction of play."""
    o = pd.read_parquet(D / "opportunities.parquet", columns=["season", "match_id", "row", "team_id", "period", "gk_id", "gk_name", "o_x", "y", "origin",
                                                              "took", "response", "post_ax", "post_ay", "shot_10"])
    n = pd.read_parquet(D / "nuisance.parquet", columns=["row", "e", "mu0", "mu1"])
    s = pd.read_parquet(D / "opportunity_scores.parquet", columns=["row", "family", "prevented", "exp_prevented", "pae"])
    d = o.merge(n, on="row", validate="1:1").merge(s, on="row", validate="1:1")
    # Opta gives sweeps up to 2022/23 no location (stored as 0, 0): blank, so they stay off the maps. The model does not use it.
    none = (d.post_ax == 0) & (d.post_ay == 0)
    return d.assign(ax=(100 - d.post_ax).mask(none), ay=(100 - d.post_ay).mask(none))


@lru_cache
def similar_shots(row, dx=4, dy=5):
    """Balls of the same type and place the keeper left alone, and where the shots within 10 s were taken from"""
    d = balls()
    r = d[d.row == row].iloc[0]
    q = d[(d.origin == r.origin) & (d.took == 0) & ((d.o_x - r.o_x).abs() < dx) & ((d.y - r.y).abs() < dy)]
    ev = pd.read_parquet(D / "events.parquet", columns=["match_id", "period", "team_id", "t", "type_id", "x", "y"])
    t0 = ev.t.reindex(q.row).values
    sh = ev[ev.type_id.isin([13, 14, 15, 16])].reset_index(names="srow")
    m = q[["match_id", "period", "team_id", "row"]].assign(t0=t0).merge(sh, on=["match_id", "period", "team_id"])
    m = m[(m.srow > m.row) & (m.t - m.t0 <= 10)].sort_values("srow").drop_duplicates("row")
    return len(q), m[["x", "y"]]


def pitch(fig, s, fx, fy, x, y, w, lo, hi=101.5, lw=1):
    """Vertical pitch that keeps its true shape. Returns axes, pitch and height in inches."""
    h = w * (hi - lo) * 1.05 / (104 * .68)
    a = fig.add_axes([fx(x), fy(y), fx(w), fy(h)]); a.set_facecolor(s.CANVAS)
    p = VerticalPitch(pitch_type="opta", line_color=s.MUTED, linewidth=lw, line_alpha=.6, pitch_color="none", line_zorder=1)
    p.draw(ax=a)
    a.set_aspect("auto"); a.set_xlim(102, -2); a.set_ylim(lo, hi)
    return a, p, h


def ball(a, s, x, y, r=.42, z=8):
    a.add_patch(Circle((x, y), r, facecolor=s.CANVAS, edgecolor=s.INK, lw=1.4, zorder=z))
    a.add_patch(RegularPolygon((x, y), 5, radius=r * .42, facecolor=s.INK, edgecolor="none", zorder=z + 1))
    for k in range(5):
        t = np.pi / 2 + k * 2 * np.pi / 5
        a.plot([x + r * .42 * np.cos(t), x + r * .95 * np.cos(t)], [y + r * .42 * np.sin(t), y + r * .95 * np.sin(t)], color=s.INK, lw=.9, zorder=z + 1)


# figure poses on a 10 x 10 canvas: head, limbs (far limbs first), gloves, ball, shadow, movement arrow
POSES = {
    "claim": dict(head=(5, 6.35), body=[(5, 5.35), (5, 3.7)], arms=[[(5, 5.35), (3.95, 6.5), (4.45, 7.95)], [(5, 5.35), (6.05, 6.5), (5.55, 7.95)]],
                  legs=[[(5, 3.7), (4.6, 2.6), (4.35, 1.5)], [(5, 3.7), (6.05, 3.25), (5.75, 2.1)]], ball=(5, 8.35), shadow=(5, 1.8), path=[(.6, 6.4), (4.2, 8.6), -.25]),
    "punch": dict(head=(4.5, 6.2), body=[(4.3, 5.2), (3.8, 3.6)], arms=[[(4.3, 5.2), (3.3, 5.5), (3.7, 6.5)], [(4.3, 5.2), (5.5, 5.9), (6.3, 7.1)]],
                  legs=[[(3.8, 3.6), (3.0, 2.7), (2.3, 1.7)], [(3.8, 3.6), (4.8, 3.0), (4.4, 1.9)]], ball=(6.8, 7.65), shadow=(3.8, 1.9), path=[(7.4, 8.0), (9.7, 8.9), 0]),
    "smother": dict(head=(5.55, 2.35), body=[(4.6, 2.0), (3.0, 1.75)], arms=[[(4.6, 2.0), (5.7, 1.45), (6.7, 1.3)], [(4.6, 2.0), (5.6, 3.25), (6.75, 2.35)]],
                    legs=[[(3.0, 1.75), (1.9, 1.35), (.7, 1.25)], [(3.0, 1.75), (2.1, 2.5), (1.0, 2.2)]], ball=(7.15, 1.75), shadow=(4, 4.6), path=[(9.8, 1.6), (7.9, 1.65), 0]),
    "controlled_collection": dict(head=(5.6, 5.0), body=[(4.8, 4.35), (3.6, 3.2)], arms=[[(4.8, 4.35), (5.35, 3.0), (6.0, 1.75)], [(4.8, 4.35), (5.9, 3.3), (6.7, 2.05)]],
                                  legs=[[(3.6, 3.2), (3.3, 1.95), (2.4, 1.15)], [(3.6, 3.2), (4.8, 2.4), (4.5, 1.15)]], ball=(6.7, 1.45), shadow=(4.4, 2.2), path=[(9.9, 1.45), (7.5, 1.45), 0]),
    "sweep": dict(head=(4.75, 6.6), body=[(4.35, 5.6), (3.75, 3.9)], arms=[[(4.35, 5.6), (3.2, 5.1), (2.6, 5.9)], [(4.35, 5.6), (5.2, 4.7), (6.1, 5.3)]],
                  legs=[[(3.75, 3.9), (2.9, 2.8), (1.5, 2.6)], [(3.75, 3.9), (5.1, 3.25), (5.0, 1.45)]], ball=(7.0, 1.45), shadow=(4, 1.9), path=[(.3, 4.4), (2.3, 4.4), 0]),
    "clearance": dict(head=(3.9, 6.6), body=[(3.95, 5.6), (4.1, 3.9)], arms=[[(3.95, 5.6), (2.8, 5.0), (2.0, 5.5)], [(3.95, 5.6), (5.0, 5.0), (5.8, 5.7)]],
                      legs=[[(4.1, 3.9), (3.8, 2.6), (3.5, 1.15)], [(4.1, 3.9), (5.2, 3.1), (6.35, 2.7)]], ball=(7.0, 3.1), shadow=(3.6, 1.5), path=[(7.6, 3.6), (9.6, 6.0), -.1])}


def keeper_figure(a, s, pose):
    q = POSES[pose]
    a.set_xlim(0, 10); a.set_ylim(.4, 9.6); a.set_aspect("equal"); a.axis("off")
    a.add_patch(Ellipse((q["shadow"][0], .85), q["shadow"][1] * 1.5, .34, facecolor=s.HAIR, edgecolor="none", zorder=1))
    line = lambda pts, lw, c, z: a.plot(*zip(*pts), color=c, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=z)
    for i, (arm, leg) in enumerate(zip(q["arms"], q["legs"])):
        line(leg, 9, s.INK, 3 + i); line(arm, 7, s.INK, 3 + i)
        a.add_patch(Circle(arm[-1], .42, facecolor=s.CORAL, edgecolor=s.CANVAS, lw=.8, zorder=11))
    line(q["body"], 15, s.INK, 5)
    a.add_patch(Circle(q["head"], .62, facecolor=s.INK, edgecolor=s.CANVAS, lw=1.2, zorder=6))
    ball(a, s, *q["ball"], r=.55)
    p, e, c = q["path"]
    a.add_patch(FancyArrowPatch(p, e, connectionstyle=f"arc3,rad={c}", arrowstyle="-|>", mutation_scale=11, color=s.CORAL, lw=1.6, ls=(0, (4, 2.5)), zorder=2))


def actions(s):
    d = base.resp.set_index("response")
    order = d.drop(index="other_intervention").sort_values("est", ascending=False)
    txt = {"claim": "Catches a high ball", "smother": "Goes down at a player's feet", "controlled_collection": "Gathers a loose or played ball",
           "punch": "Fists a high ball away", "sweep": "Leaves the line to reach it first", "clearance": "Kicks the ball away"}
    W, H = 12.0, 10.5
    fig, ax, fx, fy = frame(s, SPAN, "What a goalkeeper does to stop a shot from happening", "Shots prevented per 100 actions, by type of action", W, H,
                            [base.WIN, f"The interval for clearances ({d.lo['clearance'] * 100:.0f} to {d.hi['clearance'] * 100:.0f}) includes zero. Figures are illustrations, not tracking data."])
    for i, (k, r) in enumerate(order.iterrows()):
        x0, y0 = .6 + (i % 3) * 3.7, 5.8 - (i // 3) * 3.85
        a = fig.add_axes([fx(x0 + .1), fy(y0 - .2), fx(3.2), fy(2.95)])
        keeper_figure(a, s, k)
        t = lambda x, y, v, **kw: ax.text(fx(x0 + x), fy(y0 + y), v, transform=ax.transAxes, va="baseline", **kw)
        t(1.15, -.55, f"{r.est * 100:.0f}", ha="right", fontsize=30, family=s.SERIF, color=s.CORAL if r.lo > 0 else s.MUTED)
        bold(t(1.3, -.37, R_LBL[k], fontsize=12, color=s.INK, family=s.SANS), .5)
        t(1.3, -.6, txt[k], fontsize=8.6, color=s.MUTED, family=s.SANS)
    return fig


def one_ball(s):
    d = balls(); r = d[d.row == EX["row"]].iloc[0]
    n, sh = similar_shots(EX["row"])
    W, H = 13.4, 8.2
    fig, ax, fx, fy = frame(s, "Fortuna Sittard v PSV | 17 January 2026, 60th minute", "One cross, step by step",
                            f"{EX['passer']} crosses, {EX['keeper']} claims it", W, H,
                            [base.WIN, f"Middle: 250 random examples of the {len(sh):,} shots within 10 seconds of {n:,} crosses from about the same place that the keeper left. The model weighs more than location, so {r.mu0:.2f} is not that share."])
    lo, w, y0 = 62, 3.75, 3.3
    T = [("1", "The cross", "Played in from the side"), ("2", "If the keeper leaves it", "Where shots came from after similar balls"),
         ("3", "The keeper takes it", "Claimed in front of goal")]
    for i, (k, t, u) in enumerate(T):
        x0 = .6 + i * 4.2
        a, p, h = pitch(fig, s, fx, fy, x0, y0, w, lo)
        a.set_ylim(lo, 101.8)
        ghost = i == 1
        p.arrows(r.o_x, r.y, r.ax, r.ay, ax=a, color=s.INK, width=1.8, headwidth=5, headlength=5, zorder=8 if ghost else 4)
        p.scatter(r.o_x, r.y, ax=a, s=90, color=s.INK, zorder=5)
        if i == 0:
            p.text(r.o_x - 3.6, r.y, EX["passer"], ax=a, ha="center", va="center", fontsize=9, color=s.INK, family=s.SANS)
        if ghost:
            sh = sh.sample(250, random_state=7)
            p.scatter(sh.x, sh.y, ax=a, s=20, facecolor=s.CORAL, edgecolor=s.CANVAS, linewidth=.4, alpha=.6, zorder=6)
        if i == 2:
            p.scatter(r.ax, r.ay, ax=a, s=560, facecolor="none", edgecolor=s.CORAL, linewidth=1.6, zorder=6)
            p.scatter(r.ax, r.ay, ax=a, s=190, color=s.CORAL, zorder=7)
            p.text(r.ax - 6.5, r.ay, EX["keeper"], ax=a, ha="center", va="center", fontsize=9, color=s.INK, family=s.SANS, zorder=8,
                   bbox=dict(facecolor=s.CANVAS, edgecolor="none", pad=1.2))
        ax.text(fx(x0 + .04), fy(y0 + h + .16), k, transform=ax.transAxes, fontsize=26, color=s.CORAL, family=s.SERIF, va="baseline")
        bold(ax.text(fx(x0 + .42), fy(y0 + h + .33), t, transform=ax.transAxes, fontsize=12, color=s.INK, family=s.SANS), .5)
        ax.text(fx(x0 + .42), fy(y0 + h + .13), u, transform=ax.transAxes, fontsize=8.8, color=s.MUTED, family=s.SANS)
    B = [(f"{r.mu0:.2f}", "shots expected if it is left alone"), (f"{r.mu1:.2f}", "shots expected after the claim"),
         (f"{r.prevented:.2f}", "xShots prevented"), (f"{r.exp_prevented:.2f}", "by an average keeper on this ball"), (f"{r.pae:+.2f}", "above average")]
    for i, (v, l) in enumerate(B):
        x = .6 + 1.2 + i * 2.45
        ax.text(fx(x), fy(2.35), v, transform=ax.transAxes, ha="center", fontsize=28, family=s.SERIF, color=s.CORAL if i in (2, 4) else s.INK)
        ax.text(fx(x), fy(2.05), l, transform=ax.transAxes, ha="center", fontsize=8.6, family=s.SANS, color=s.MUTED)
        if i < 4:
            ax.text(fx(x + 1.225), fy(2.4), "−=−="[i], transform=ax.transAxes, ha="center", fontsize=20, color=s.MUTED, family=s.SANS)
    ax.text(fx(.6), fy(1.45), f"An average keeper takes this ball {r.e:.0%} of the time, so only part of the {r.mu0:.2f} is already expected.", transform=ax.transAxes,
            fontsize=9.6, color=s.INK, family=s.SANS)
    return fig


ORDER = ["set_pieces", "ground_and_loose", "crosses", "deep_forward_balls"]


@lru_cache
def family_rates():
    """Per 100 taken: shots prevented (published effect) and shots that still came (observed)"""
    e = base.eff[(base.eff["sample"] == "all") & (base.eff.by == "family")].set_index("group").est * 100
    d = balls(); t = d[(d.took == 1) & d.e.between(.01, .99)]
    g = t.groupby("family").shot_10.agg(["mean", "size"])
    return pd.DataFrame({"prevented": e, "still": g["mean"] * 100, "n": g["size"]}).loc[ORDER]


def ball_types(s):
    d = balls(); f = family_rates()
    d = d[(d.took == 1) & (d.season == LAST) & d.ax.notna()]
    W, H, N = 12.5, 8.0, 60
    fig, ax, fx, fy = frame(s, "Eredivisie 2025/26 | Balls taken by goalkeepers", "Four types of ball, four different jobs",
                            f"From where the opponent played it to where the keeper took it, {N} random examples of each", W, H,
                            ["Large number: shots prevented per 100 balls taken, Eredivisie 2016/17 to 2026/27. The keeper defends the goal at the top.",
                             "Lines join two recorded points, not the flight of the ball. Loose touches and take-ons start where the opponent last played it."])
    w = 2.62
    for i, k in enumerate(ORDER):
        x0 = .6 + i * 2.88
        a, p, h = pitch(fig, s, fx, fy, x0, 1.45, w, 0, lw=.9)
        q = d[d.family == k].sample(N, random_state=7)
        for alpha, lo_, hi_ in ((.18, 0, .5), (.45, .5, 1)):
            p.lines(q.o_x + (q.ax - q.o_x) * lo_, q.y + (q.ay - q.y) * lo_, q.o_x + (q.ax - q.o_x) * hi_, q.y + (q.ay - q.y) * hi_, ax=a, color=s.INK, lw=1, alpha=alpha, zorder=3)
        p.scatter(q.o_x, q.y, ax=a, s=9, color=s.INK, alpha=.6, zorder=4)
        p.scatter(q.ax, q.ay, ax=a, s=26, facecolor=s.CORAL, edgecolor=s.CANVAS, linewidth=.5, zorder=5)
        ax.text(fx(x0), fy(1.45 + h + .14), f"{f.prevented[k]:.0f}", transform=ax.transAxes, fontsize=28, color=s.CORAL, family=s.SERIF)
        bold(ax.text(fx(x0 + .62), fy(1.45 + h + .33), F_LBL[k], transform=ax.transAxes, fontsize=11, color=s.INK, family=s.SANS), .5)
        ax.text(fx(x0 + .62), fy(1.45 + h + .14), f"{len(d[d.family == k]):,} taken", transform=ax.transAxes, fontsize=8.4, color=s.MUTED, family=s.SANS)
    return fig


def hundred(s):
    f = family_rates()
    W, H = 12.5, 6.9
    fig, ax, fx, fy = frame(s, SPAN, "Out of 100 balls the keeper takes", "How many shots are prevented, and how many still come", W, H,
                            [base.WIN, "Prevented shots are a model estimate. Shots that still came are counted. Rounded to whole balls."])
    for i, (k, r) in enumerate(f.iterrows()):
        x0 = .6 + i * 2.88
        a = fig.add_axes([fx(x0), fy(1.75), fx(2.55), fy(2.55)]); a.set_xlim(-.6, 9.6); a.set_ylim(-.6, 9.6); a.axis("off"); a.set_aspect("equal")
        np_, ns = round(r.prevented), round(r.still)
        for j in range(100):
            x, y = j % 10, 9 - j // 10
            if j < np_:
                a.add_patch(Circle((x, y), .41, facecolor=s.CORAL, edgecolor="none"))
            elif j < np_ + ns:
                ball(a, s, x, y, r=.41)
            else:
                a.add_patch(Circle((x, y), .41, facecolor="none", edgecolor=s.MUTED, lw=.8, alpha=.55))
        bold(ax.text(fx(x0 + .05), fy(4.68), F_LBL[k], transform=ax.transAxes, fontsize=12, color=s.INK, family=s.SANS), .5)
        ax.text(fx(x0 + .05), fy(4.44), f"{np_} prevented, {ns} still a shot", transform=ax.transAxes, fontsize=9, color=s.MUTED, family=s.SANS)
    k = fig.add_axes([fx(.6), fy(1.2), fx(9), fy(.36)]); k.set_xlim(0, 9); k.set_ylim(0, .36); k.axis("off")
    for x, t, c in ((.12, "Shot prevented", 0), (2.1, "Still a shot within 10 seconds", 1), (5.1, "No shot either way", 2)):
        if c == 1:
            ball(k, s, x, .18, r=.1)
        else:
            k.add_patch(Circle((x, .18), .1, facecolor=s.CORAL if c == 0 else "none", edgecolor="none" if c == 0 else s.MUTED, lw=.8))
        k.text(x + .2, .18, t, va="center", fontsize=9, color=s.INK, family=s.SANS)
    return fig


def where_actions(s):
    d = balls(); d = d[(d.took == 1) & d.ax.notna()]
    W, H = 12.0, 8.9
    fig, ax, fx, fy = frame(s, SPAN, "Where each action happens", "Location of the keeper's action, stronger colour where it happens more often", W, H,
                            ["Distance: median metres from the goal line. Each map has its own scale, so compare shapes, not shades.",
                             "The keeper defends the goal at the top. Opta has no location for 1,079 sweeps up to 2022/23, so the sweep map leaves them out."])
    cm = LinearSegmentedColormap.from_list("m", [s.CANVAS, s.CORAL])
    w = 3.4
    for i, k in enumerate(["claim", "punch", "smother", "controlled_collection", "sweep", "clearance"]):
        q = d[d.response == k]
        x0, y0 = .6 + (i % 3) * 3.7, 4.55 - (i // 3) * 3.0
        a, p, h = pitch(fig, s, fx, fy, x0, y0, w, 64)
        z, xe, ye = np.histogram2d(q.ax, q.ay, bins=(np.linspace(60, 100, 81), np.linspace(0, 100, 137)))
        z = gaussian_filter(z, 2.2, mode="nearest"); z /= z.max()
        a.contourf((ye[1:] + ye[:-1]) / 2, (xe[1:] + xe[:-1]) / 2, z, levels=np.linspace(.04, 1, 13), cmap=cm, vmin=0, vmax=1, zorder=0)
        bold(ax.text(fx(x0 + .05), fy(y0 + h + .32), R_LBL[k], transform=ax.transAxes, fontsize=12, color=s.INK, family=s.SANS), .5)
        ax.text(fx(x0 + .05), fy(y0 + h + .1), f"{len(q):,} actions, {q.post_ax.median() * 1.05:.1f} m from goal", transform=ax.transAxes, fontsize=9, color=s.MUTED, family=s.SANS)
    return fig


def territory(s, name=KEEPER, season=LAST, gid=None, team=None, minutes=None):
    d = balls(); who = d.gk_id == gid if gid else d.gk_name == name
    q = d[who & (d.season == season) & (d.took == 1)].sort_values("prevented")
    W, H, lo = 10.0, 10.9, 40
    v = q.prevented.sum()
    q0, q = q, q[q.ax.notna()]
    top, rest = q.tail(10), q.iloc[:-10]
    note = "Lines: the ten balls worth most, from where the opponent played them. The keeper defends the goal at the top."
    if (top.o_x < lo).any():
        note = "Lines: the ten balls worth most. Lines that leave the map start deeper. The keeper defends the goal at the top."
    miss = len(q0) - len(q)
    notes = [base.WIN, note] if not miss else [base.WIN + f" {miss} sweep{'s' * (miss > 1)} without a location not drawn.", note]
    if q0.tail(10).ax.isna().any():
        notes[1] = notes[1].replace("the ten balls worth most", "the ten balls worth most among those with a location")
    fig, ax, fx, fy = frame(s, f"{name} | " + (f"{team} | " if team else "") + f"Eredivisie {season[:4]}/{season[-2:]}" + (" so far" if season > LAST else ""), "Every ball taken, and what it was worth",
                            f"{len(q0)} actions" + (f" in {minutes:,.0f} minutes" if minutes else "") + f", {v:.0f} xShots prevented in total", W, H, notes)
    a, p, h = pitch(fig, s, fx, fy, .9, 1.95, W - 1.8, lo)
    size = lambda v: 14 + 900 * np.clip(v, 0, None)
    p.lines(top.o_x, top.y, top.ax, top.ay, ax=a, color=s.CORAL, lw=1.4, alpha=.8, zorder=3)
    p.scatter(top.o_x, top.y, ax=a, s=22, color=s.CORAL, zorder=3)
    for z, g, c, al in ((4, rest, s.INK, .62), (5, top, s.CORAL, .95)):
        p.scatter(g.ax, g.ay, ax=a, s=size(g.prevented), facecolor=c, edgecolor=s.CANVAS, linewidth=.8, alpha=al, zorder=z)
    k = fig.add_axes([fx(.9), fy(1.25), fx(8.2), fy(.6)]); k.set_xlim(0, 8.2); k.set_ylim(0, .6); k.axis("off")
    k.text(0, .3, "xShots prevented", va="center", fontsize=9, color=s.MUTED, family=s.SANS)
    for x, v in ((1.6, .05), (2.5, .2), (3.45, .4), (4.5, .6)):
        k.scatter(x, .3, s=size(v), facecolor=s.INK, edgecolor=s.CANVAS, alpha=.62); k.text(x + .24, .3, f"{v:.2f}", va="center", fontsize=9, color=s.INK, family=s.SANS)
    k.scatter(5.7, .3, s=120, color=s.CORAL); k.text(5.88, .3, "Ten balls worth most", va="center", fontsize=9, color=s.INK, family=s.SANS)
    return fig


def territory_list(floor=900):
    """The 19 pizza-plot keepers, each with the latest completed season of 900+ minutes, else the season with most minutes"""
    z = importlib.import_module("07_pizza_plots")
    m = z.mins[z.mins.player_id.isin(z.WHO.index)].sort_values("match_id")
    m = m.groupby(["player_id", "season"]).agg(minutes=("minutes", "sum"), teams=("team_id", lambda x: list(dict.fromkeys(x)))).reset_index()
    out = []
    for gid, k in z.WHO.iterrows():
        g = m[m.player_id == gid]
        full = g[(g.season < z.NOW) & (g.minutes >= floor)]
        r = full.sort_values("season").iloc[-1] if len(full) else g.loc[g.minutes.idxmax()]
        team = " and ".join(z.SHORT.get(z.TEAM[t], z.TEAM[t]) for t in r.teams)
        out.append((k.slug, dict(name=k["name"], season=r.season, gid=gid, team=team, minutes=r.minutes)))
    return out


def stay_or_come(s):
    d = balls(); r = d[d.row == EX["row"]].iloc[0]
    W, H = 11.0, 9.3
    fig, ax, fx, fy = frame(s, "How Expected Shot Prevention works", "One cross, two decisions", "What the same ball does to the score if the keeper stays or comes", W, H,
                            ["Shots: how many times in 100 the model expects an opponent shot within 10 seconds of this cross.",
                             f"An average keeper takes this ball {r.e:.0%} of the time. The keeper's position on the line is an illustration."])
    lo, w, y0 = 74, 4.6, 5.05
    for i, (name, sub, m, v) in enumerate((("The keeper stays", "The ball is left alone", r.mu0, -r.exp_prevented), ("The keeper comes", "The ball is claimed", r.mu1, r.pae))):
        x0 = .6 + i * 5.2
        a, p, h = pitch(fig, s, fx, fy, x0, y0, w, lo)
        T = lambda x, y, u, **k: ax.text(fx(x0 + x), fy(y), u, transform=ax.transAxes, **{"family": s.SANS, **k})
        gx, gy = (r.ax, r.ay) if i else (99.0, 50)
        p.arrows(r.o_x, r.y, r.ax, r.ay, ax=a, color=s.INK, width=1.8, headwidth=5, headlength=5, zorder=4)
        p.scatter(r.o_x, r.y, ax=a, s=90, color=s.INK, zorder=5)
        if i:
            p.scatter(gx, gy, ax=a, s=560, facecolor="none", edgecolor=s.CORAL, linewidth=1.6, zorder=6)
        p.scatter(gx, gy, ax=a, s=190, color=s.CORAL, zorder=7)
        bold(T(.02, y0 + h + .36, name, fontsize=14, color=s.INK), .6)
        T(.02, y0 + h + .13, sub, fontsize=9.4, color=s.MUTED)
        n = round(m * 100)
        bold(T(.02, 4.62, f"{n} shot{'s' * (n != 1)} in 100", fontsize=12, color=s.INK), .5)
        g = fig.add_axes([fx(x0), fy(3.05), fx(w), fy(w * 6 / 20)]); g.set_xlim(-.5, 19.5); g.set_ylim(-1, 5); g.axis("off")
        for j in range(100):
            x, y = j % 20, 4 - j // 20
            if j < n:
                ball(g, s, x, y, r=.41)
            else:
                g.add_patch(Circle((x, y), .41, facecolor="none", edgecolor=s.MUTED, lw=.8, alpha=.5))
        T(.02, 2.05, f"{v:+.2f}".replace("-", "\u2212"), fontsize=44, family=s.SERIF, color=s.CORAL if v > 0 else s.INK)
        T(1.75, 2.2, "shots prevented, compared\nwith an average keeper", fontsize=9.6, color=s.MUTED, linespacing=1.4)
    return fig


CHARTS = {"18_one_ball_explained": one_ball, "19_keeper_actions": actions, "20_four_types_of_ball": ball_types,
          "21_out_of_100_balls": hundred, "22_where_actions_happen": where_actions, "23_keeper_territory": territory,
          "29_stay_or_come": stay_or_come}
if __name__ == "__main__":
    if "--territory" in sys.argv:           # one map per keeper -> Territory maps/<Theme>/
        pick = [q for q in sys.argv[1:] if not q.startswith("--")]
        for k, kw in territory_list():
            if not pick or k in pick:
                render_all(lambda s, kw=kw: territory(s, **kw), f"xprevention_territory_{k}", base.ROOT / "Territory maps",
                           themes=["Fog"] if "--fog" in sys.argv else None)
                print("rendered", k, kw["team"], kw["season"], round(kw["minutes"]), flush=True)
        sys.exit()
    for n in [q for q in sys.argv[1:] if not q.startswith("--")] or list(CHARTS):
        render_all(CHARTS[n], n, OUT, themes=["Fog"] if "--fog" in sys.argv else None)
        print("rendered", n, flush=True)
    print(family_rates().round(1))
