"""xPrevention 1.2 step 6: charts, all seven themes -> Visuals/<Theme>/<name>_<theme>.png

01_xshots_by_action   02_xshots_by_ball   03_keepers_2025_26   04_keepers_career
05_profiles_2025_26   06_what_repeats     07_test_calibration  08_where_on_the_pitch
09_through_ball_starts
10_total_2026_27      11 to 15: one leaderboard per type of ball, 2025/26
16_replacement_2025_26   17_replacement_career
"""
from __future__ import annotations

import json
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
from pathlib import Path
from wa_all import render_all
from wa_elements import wa_interval
from wa_providers import draw_provider_credit

ROOT = Path(__file__).resolve().parent
D, OUT = ROOT / "data", ROOT / "Visuals"
LAST = "2025-2026"
CREDIT = "Model: Waltzing Analytics xPrevention 1.2"
SPAN = "Eredivisie 2016/17 to 2026/27"
eff, resp = pd.read_csv(D / "effects.csv"), pd.read_csv(D / "effects_by_response.csv")
season, career = pd.read_csv(D / "gk_season.csv"), pd.read_csv(D / "gk_career.csv")
rep, mod = json.load(open(D / "keeper_report.json")), json.load(open(D / "model_report.json"))
cur = season[(season.season == LAST) & season.qualified]
R_LBL = {"claim": "Claim", "punch": "Punch", "sweep": "Sweep", "smother": "Smother or tackle", "clearance": "Clearance",
         "controlled_collection": "Pick-up or recovery", "other_intervention": "Other"}
O_LBL = {"set_piece_delivery": "Corner or free kick", "throw_in": "Throw-in", "cutback": "Cutback", "cross": "Open-play cross",
         "through_ball": "Through ball", "direct_ball_in_behind": "Deep forward ball", "dribble_or_carry": "Take-on",
         "rebound_or_loose_ball": "Loose touch", "other": "Other final-third pass"}


def bold(t, w=0.6):
    t.set_path_effects([pe.withStroke(linewidth=w, foreground=t.get_color())])
    return t


def frame(s, eyebrow, title, sub, W, H, notes):
    fig, ax, fx, fy = s.setup_figure(W, H)
    s.draw_masthead(fig, ax, fx, fy, eyebrow, title, sub)
    s.draw_footer(fig, ax, fx, fy, "")
    draw_provider_credit(ax, fx, fy, s, ["opta"])
    ax.text(fx(1.9), fy(0.30), CREDIT, transform=ax.transAxes, va="center", fontsize=7.4, color=s.MUTED, family=s.SANS)
    for i, n in enumerate(notes[::-1]):
        ax.text(fx(0.6), fy(0.72 + 0.2 * i), n, transform=ax.transAxes, fontsize=8.4, color=s.MUTED, family=s.SANS)
    return fig, ax, fx, fy


def panel(fig, s, fx, fy, x, y, w, h, grid="x"):
    a = fig.add_axes([fx(x), fy(y), fx(w), fy(h)])
    a.set_facecolor(s.CANVAS)
    for sp in a.spines.values():
        sp.set_visible(False)
    a.tick_params(colors=s.MUTED, labelsize=9, length=0)
    a.grid(axis=grid, color=s.HAIR, linewidth=0.8)
    a.set_axisbelow(True)
    return a


num = lambda v, n=2: f"{v:+.{n}f}" if abs(round(v, n)) > 0 else f"{0:.{n}f}"
WIN = "Shots prevented: chance of an opponent shot within 10 seconds, without the keeper's action minus with it."


def effect(s, d, lab, title, sub, notes, H, nlab):
    W = 10.0
    fig, ax, fx, fy = frame(s, SPAN, title, sub, W, H, notes)
    n, bot, h = len(d), 1.65, H - 1.65 - 2.0
    a = panel(fig, s, fx, fy, 3.1, bot, 6.2, h)
    for y, (_, r) in zip(range(n - 1, -1, -1), d.iterrows()):
        wa_interval(a, s, y, r.est * 100, r.lo * 100, r.hi * 100, highlight=r.lo > 0)
        a.text(r.est * 100, y + .24, f"{r.est * 100:.0f}", ha="center", va="bottom", fontsize=9, color=s.INK, family=s.SANS, zorder=7,
               bbox=dict(facecolor=s.CANVAS, edgecolor="none", pad=.8))
        yy = bot + (y + .6) / (n + .35) * h
        bold(ax.text(fx(.6), fy(yy + .1), lab[r.key], transform=ax.transAxes, va="center", fontsize=10.4, color=s.INK, family=s.SANS), .4)
        ax.text(fx(.6), fy(yy - .12), nlab(r), transform=ax.transAxes, va="center", fontsize=7.8, color=s.MUTED, family=s.SANS)
    a.axvline(0, color=s.MUTED, linestyle=(0, (3, 3)), linewidth=1)
    a.set_yticks([]); a.set_ylim(-.6, n - .25)
    a.set_xlabel("Shots prevented per 100 interventions", color=s.MUTED, fontsize=9)
    return fig


def by_action(s):
    d = resp[resp.response != "other_intervention"].rename(columns={"response": "key"}).sort_values("est", ascending=False)
    return effect(s, d, R_LBL, "A claim prevents nearly twice as many shots as a punch", "Compared with not intervening on the same kind of ball",
                  [WIN, "Bars show 95% intervals over matches, coral if above zero."], 7.6, lambda r: f"{r.n:,} actions")


def by_ball(s):
    d = eff[(eff["sample"] == "all") & (eff.by == "origin")].rename(columns={"group": "key"}).sort_values("est", ascending=False)
    return effect(s, d, O_LBL, "Every second through ball taken is a shot prevented", "Compared with not intervening on the same kind of ball",
                  [WIN, "Bars show 95% intervals over matches, coral if above zero."], 9.2, lambda r: f"{r.taken:,} taken by keepers")


def board(s, d, eyebrow, title, sub, notes, H, c="pae"):
    W = 11.0
    fig, ax, fx, fy = frame(s, eyebrow, title, sub, W, H, notes)
    bot = 1.35 + .2 * len(notes)
    n, h = len(d), H - bot - 2.2
    a = panel(fig, s, fx, fy, 2.4, bot, 5.6, h)
    ys = np.arange(n)[::-1]
    for y, (_, r) in zip(ys, d.iterrows()):
        clear = r[c + "_p90_lo"] > 0
        wa_interval(a, s, y, r[c + "_p90"], r[c + "_p90_lo"], r[c + "_p90_hi"], highlight=clear)
        a.scatter(r[c + "_shrunk"], y, marker="D", s=24, facecolor=s.CANVAS, edgecolor=s.INK, linewidth=1.2, zorder=6)
        yy = bot + (y + .7) / (n + .4) * h
        ax.text(fx(2.3), fy(yy), r["name"], transform=ax.transAxes, ha="right", va="center", fontsize=9.8, color=s.INK, family=s.SANS)
        for x, t, col in ((8.55, num(r[c + '_shrunk']), s.INK), (9.35, num((r.taken / r.exp_taken - 1) * 100, 0) + "%", s.INK),
                          (10.0, r[c + "_confidence"], s.INK if r[c + "_confidence"] == "high" else s.MUTED)):
            ax.text(fx(x), fy(yy), t, transform=ax.transAxes, ha="center" if x < 10 else "left", va="center", fontsize=9, color=col, family=s.SANS)
    for x, t, ha in ((8.55, "adjusted", "center"), (9.35, "balls taken", "center"), (10.0, "confidence", "left")):
        ax.text(fx(x), fy(bot + h + .06), t, transform=ax.transAxes, ha=ha, fontsize=8.2, color=s.MUTED, family=s.SANS)
    a.axvline(0, color=s.MUTED, linestyle=(0, (3, 3)), linewidth=1)
    a.text(0, n - .45, " average keeper", fontsize=8, color=s.MUTED, family=s.SANS, va="bottom")
    a.set_yticks([]); a.set_ylim(-.7, n - .3)
    a.set_xlabel("xShots prevented per 90 above an average keeper facing the same balls", color=s.MUTED, fontsize=9)
    return fig


NOTE = ["Dot and bar: xShots prevented above expected, with 95% interval, coral if above zero. A shot counts within 10 seconds of the ball.",
        "Diamond and 'adjusted': pulled towards average by how noisy the score is. Balls taken: compared with an average keeper."]


def keepers(s):
    return board(s, cur.sort_values("pae_shrunk", ascending=False), "Eredivisie 2025/26 | Goalkeepers, 900+ minutes",
                 "Who takes shots out of the game", "xShots prevented above expected per 90, saves and passing excluded", NOTE, 10.6)


def keepers_career(s):
    d = career[career.minutes >= 9000].sort_values("pae_shrunk", ascending=False)
    return board(s, d, f"{SPAN} | Goalkeepers, 9,000+ minutes", "The long view: shots prevented over a decade",
                 "xShots prevented above expected per 90, saves and passing excluded", NOTE, 9.8)


F_LBL = {"crosses": "Crosses", "set_pieces": "Set pieces", "through_balls": "Through balls", "deep_forward_balls": "Deep forward balls", "ground_and_loose": "Other and loose"}


def profiles(s):
    d = cur.sort_values("pae_shrunk", ascending=False)
    q = pd.DataFrame(rep["reliability"]).set_index("metric")
    W, H = 14.6, 10.6
    fig, ax, fx, fy = frame(s, "Eredivisie 2025/26 | Goalkeepers, 900+ minutes", "Where each keeper prevents his shots",
                            "xShots prevented above expected per 90, by type of ball", W, H,
                            ["Dot and bar: observed, with 95% interval, coral if above zero. The five parts add up to the total score. Keepers sorted by total.",
                             "Repeats: correlation with the same score a year later. Low values describe this season, they do not rate the keeper."])
    n, bot, h = len(d), 1.6, H - 1.6 - 2.6
    lo, hi = min(d[f"pae_{f}_p90_lo"].min() for f in F_LBL), max(d[f"pae_{f}_p90_hi"].max() for f in F_LBL)
    for i, (f, l) in enumerate(F_LBL.items()):
        x0, c = 2.35 + i * 2.38, f"pae_{f}_p90"
        a = panel(fig, s, fx, fy, x0, bot, 2.15, h)
        for y, (_, r) in zip(range(n - 1, -1, -1), d.iterrows()):
            wa_interval(a, s, y, r[c], r[c + "_lo"], r[c + "_hi"], highlight=r[c + "_lo"] > 0)
        a.axvline(0, color=s.MUTED, ls=(0, (3, 3)), lw=1); a.set_yticks([]); a.set_ylim(-.7, n - .3); a.set_xlim(lo - .01, hi + .01)
        bold(ax.text(fx(x0), fy(bot + h + .34), l, transform=ax.transAxes, fontsize=11, color=s.INK, family=s.SANS))
        ax.text(fx(x0), fy(bot + h + .12), f"repeats: {q.loc[f'pae_{f}', 'year_to_year']:.2f}", transform=ax.transAxes, fontsize=8.6, color=s.MUTED, family=s.SANS)
    for y, (_, r) in zip(range(n - 1, -1, -1), d.iterrows()):
        ax.text(fx(2.2), fy(bot + (y + .7) / (n + .4) * h), r["name"], transform=ax.transAxes, ha="right", va="center", fontsize=9.8, color=s.INK, family=s.SANS)
    return fig


def readable(s, bg):
    """INK or CANVAS, whichever has the higher contrast on this background"""
    from matplotlib.colors import to_rgb
    lum = lambda c: float(np.dot([v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in to_rgb(c)], [.2126, .7152, .0722]))
    k = lambda c: (max(lum(c), lum(bg)) + .05) / (min(lum(c), lum(bg)) + .05)
    return max((s.INK, s.CANVAS), key=k)


def pitch_map(s):
    from mplsoccer import VerticalPitch
    from matplotlib.colors import LinearSegmentedColormap
    d = pd.read_parquet(D / "opportunity_scores.parquet", columns=["o_x", "y", "prevented", "took"])
    d = d[d.took == 1]
    W, H = 9.0, 9.4
    fig, ax, fx, fy = frame(s, SPAN, "Where the prevented shots come from", "xShots prevented by keepers, by where the opponent played the ball", W, H,
                            [WIN, "Each number is the zone's share of all xShots prevented. The keeper defends the goal at the top."])
    a = fig.add_axes([fx(.9), fy(1.3), fx(W - 1.8), fy(H - 1.3 - 1.75)]); a.set_facecolor(s.CANVAS)
    p = VerticalPitch(pitch_type="opta", half=False, line_color=s.MUTED, linewidth=1, pitch_color="none", line_zorder=3)
    p.draw(ax=a)
    cm = LinearSegmentedColormap.from_list("m", [s.CANVAS, s.CORAL])
    b = p.bin_statistic(d.o_x, d.y, values=d.prevented, statistic="sum", bins=(12, 5))
    z = b["statistic"] / d.prevented.sum()
    p.heatmap(b | {"statistic": z}, ax=a, cmap=cm, vmin=0, vmax=z.max(), zorder=1)
    a.set_ylim(33, 101.5)
    for i in range(z.shape[0]):
        for j in range(z.shape[1]):
            cx, cy = b["cx"][i, j], b["cy"][i, j]
            if cx > 33 and z[i, j] >= .005:
                p.text(cx, cy, f"{z[i, j]:.0%}", ax=a, ha="center", va="center", fontsize=9.5, family=s.SANS, zorder=5,
                       color=readable(s, cm(z[i, j] / z.max())))
    return fig


def repeats(s):
    q = pd.DataFrame(rep["reliability"]).set_index("metric")
    L = [("pae", "1.2  xShots prevented above expected"), ("pae_crosses", "1.2  Crosses"), ("pae_set_pieces", "1.2  Set pieces"),
         ("pae_ground_and_loose", "1.2  Other and loose balls"), ("pae_through_balls", "1.2  Through balls"), ("pae_deep_forward_balls", "1.2  Deep forward balls"),
         ("v11_sae_shot", "1.1  Shot swing above expected"), ("v11_pae_xg", "1.1  xG prevented above expected"),
         ("v10_pae", "1.0  xG prevented above expected")]
    W, H = 12.0, 8.2
    fig, ax, fx, fy = frame(s, SPAN, "What repeats, and what does not", "Correlation of each score with itself, per 90 above expected", W, H,
                            [f"Within season: odd vs even matches, {rep['split_half_n']} keeper-seasons. Year to year: {rep['year_to_year_n']} consecutive pairs, "
                             "900+ minutes each.", "Bars show 95% intervals."])
    n, bot, h = len(L), 1.75, H - 1.75 - 2.55
    for x0, k, t in ((4.0, "split_half", "Within season"), (8.0, "year_to_year", "Year to year")):
        a = panel(fig, s, fx, fy, x0, bot, 3.4, h)
        for y, (m, _) in zip(range(n - 1, -1, -1), L):
            v, (lo, hi) = q.loc[m, k], q.loc[m, k + "_ci"]
            wa_interval(a, s, y, v, lo, hi, highlight=m == "pae")
            a.text(.93, y, f"{v:.2f}", ha="right", va="center", fontsize=9, color=s.INK, family=s.SANS)
        a.axvline(0, color=s.MUTED, ls=(0, (3, 3)), lw=1); a.set_xlim(-.18, .95); a.set_ylim(-.6, n - .4); a.set_yticks([])
        bold(ax.text(fx(x0), fy(bot + h + .15), t, transform=ax.transAxes, fontsize=12, color=s.INK, family=s.SANS))
    for y, (_, l) in zip(range(n - 1, -1, -1), L):
        ax.text(fx(.6), fy(bot + (y + .6) / (n + .2) * h), l, transform=ax.transAxes, va="center", fontsize=10, color=s.INK, family=s.SANS)
    return fig


def calibration(s):
    P = [("e", "Keeper takes the ball"), ("mu0", "Shot, no intervention"), ("mu1", "Shot, after his action"),
         ("mb1", "Shot, action type unknown")]
    W, H = 13.0, 5.9
    n = pd.read_csv(D / "split.csv").test.sum()
    fig, ax, fx, fy = frame(s, f"{SPAN} | {n} matches held out", "Predictions against what happened",
                            "Balls sorted into ten equal groups by prediction, on matches no model saw", W, H,
                            ["Dashed line: perfect calibration. AUC: 0.5 is a coin flip, 1.0 is perfect sorting."])
    for i, (k, t) in enumerate(P):
        z = mod[k]["test"]; p, o = np.array(z["reliability"]["pred"]), np.array(z["reliability"]["obs"])
        x0 = .95 + i * 3.05
        a = panel(fig, s, fx, fy, x0, 1.35, 2.4, 1.95, "both")
        m = max(p.max(), o.max()) * 1.1
        a.plot([0, m], [0, m], color=s.MUTED, ls=(0, (3, 3)), lw=1); a.plot(p, o, color=s.CORAL, lw=1.4)
        a.scatter(p, o, s=24, color=s.CORAL, zorder=4); a.set_xlim(0, m); a.set_ylim(0, m)
        a.locator_params(nbins=4); a.tick_params(labelsize=8)
        bold(ax.text(fx(x0 - .25), fy(3.72), t, transform=ax.transAxes, fontsize=9, color=s.INK, family=s.SANS), .4)
        ax.text(fx(x0 - .25), fy(3.48), f"AUC {z['roc_auc']:.2f}  |  slope {z['cal_slope']:.2f}", transform=ax.transAxes, fontsize=8.2, color=s.MUTED, family=s.SANS)
    return fig


def through_map(s):
    from mplsoccer import VerticalPitch
    from matplotlib.colors import LinearSegmentedColormap
    d = pd.read_parquet(D / "opportunity_scores.parquet", columns=["o_x", "y", "prevented", "took", "origin"])
    d = d[d.origin == "through_ball"]
    W, H = 9.0, 9.4
    fig, ax, fx, fy = frame(s, SPAN, "The deeper the pass, the more the keeper takes", f"Share of {len(d):,} through balls taken by the keeper, by where they were played", W, H,
                            ["Large number: share of through balls the keeper took. Small: number played, and xShots prevented in total.",
                             "The keeper defends the goal at the top. Zones with fewer than 50 through balls are left blank."])
    a = fig.add_axes([fx(.9), fy(1.3), fx(W - 1.8), fy(H - 1.3 - 1.75)]); a.set_facecolor(s.CANVAS)
    p = VerticalPitch(pitch_type="opta", line_color=s.MUTED, linewidth=1, line_alpha=.45, pitch_color="none", line_zorder=3)
    p.draw(ax=a)
    f = lambda v, st: p.bin_statistic(d.o_x, d.y, values=v, statistic=st, bins=(8, 3))
    n, pr, b = f(d.took, "count")["statistic"], f(d.prevented, "sum")["statistic"], f(d.took, "mean")
    z = np.where(n >= 50, b["statistic"], np.nan)
    m = np.nanmax(z)
    cm = LinearSegmentedColormap.from_list("m", [s.CANVAS, s.CORAL])
    p.heatmap(b | {"statistic": z}, ax=a, cmap=cm, vmin=0, vmax=m, zorder=1)
    a.set_ylim(24, 101.5)
    for i, j in np.argwhere(~np.isnan(z)):
        cx, cy = b["cx"][i, j], b["cy"][i, j]
        if cx > 25:
            col = readable(s, cm(z[i, j] / m))
            p.text(cx + 1.4, cy, f"{z[i, j]:.0%}", ax=a, ha="center", va="center", fontsize=14, color=col, family=s.SANS, zorder=5)
            p.text(cx - 2.4, cy, f"{n[i, j]:,.0f} played | {pr[i, j]:.0f} prevented", ax=a, ha="center", va="center", fontsize=7.6, color=col, family=s.SANS, zorder=5)
    return fig


def leaderboard(season, cat, title, sub):
    def build(s):
        t = pd.read_csv(D / "xprevention_season.csv")
        d = t[(t.season == season) & (t.category == cat) & t.qualified].sort_values("adjusted", ascending=False)
        d = d.rename(columns={"above_p90": "x_p90", "lo": "x_p90_lo", "hi": "x_p90_hi", "adjusted": "x_shrunk", "confidence": "x_confidence"})
        r = pd.DataFrame(rep["reliability"]).set_index("metric").loc["pae" if cat == "total" else f"pae_{cat}", "year_to_year"]
        rate = d.use.iloc[0] == "rate"
        last = f"Year-to-year correlation {r:.2f}: " + ("the score says something about the keeper." if rate else "read this as a description of the season, not as a rating.")
        return board(s, d, f"Eredivisie {season[:4]}/{season[-2:]} | Goalkeepers, 900+ minutes", title, sub, NOTE + [last], 3.95 + .3 * len(d), "x")
    return build


def replacement(kind, floor, eyebrow, title, sub):
    """total xShots prevented above a replacement keeper"""
    def build(s):
        t = pd.read_csv(D / f"xprevention_{kind}.csv")
        t = t[(t.category == "total") & (t.minutes >= floor)]
        d = (t[t.season == LAST] if kind == "season" else t).sort_values("repl", ascending=False)
        lv = json.load(open(D / "keeper_prior.json"))["replacement"]["total"]
        W, n = 11.0, len(d)
        H = 3.95 + .3 * n
        fig, ax, fx, fy = frame(s, eyebrow, title, sub, W, H,
                                [f"Replacement: stand-ins with under 900 minutes for their club in a season. They prevent {-lv['per90']:.2f} shots per 90 fewer than an average keeper",
                                 f"(95% interval {-lv['hi']:.2f} to {-lv['lo']:.2f}). Bars: 95% interval, including the doubt about that level. Coral if above zero."])
        bot = 1.75; h = H - bot - 2.2
        a = panel(fig, s, fx, fy, 2.4, bot, 5.6, h)
        for y, (_, r) in zip(range(n - 1, -1, -1), d.iterrows()):
            wa_interval(a, s, y, r.repl, r.repl_lo, r.repl_hi, highlight=r.repl_lo > 0)
            yy = bot + (y + .7) / (n + .4) * h
            ax.text(fx(2.3), fy(yy), r["name"], transform=ax.transAxes, ha="right", va="center", fontsize=9.8, color=s.INK, family=s.SANS)
            for x, v, col in ((8.55, num(r.repl, 1), s.INK), (9.4, num(r.above, 1), s.MUTED), (10.2, f"{r.minutes:,.0f}", s.MUTED)):
                ax.text(fx(x), fy(yy), v, transform=ax.transAxes, ha="center", va="center", fontsize=9, color=col, family=s.SANS)
        for x, v in ((8.55, "vs replacement"), (9.4, "vs average"), (10.2, "minutes")):
            ax.text(fx(x), fy(bot + h + .06), v, transform=ax.transAxes, ha="center", fontsize=8.2, color=s.MUTED, family=s.SANS)
        a.axvline(0, color=s.MUTED, ls=(0, (3, 3)), lw=1)
        a.text(0, n - .45, " replacement keeper", fontsize=8, color=s.MUTED, family=s.SANS, va="bottom")
        a.set_yticks([]); a.set_ylim(-.7, n - .3)
        a.set_xlabel("Total xShots prevented above a replacement keeper", color=s.MUTED, fontsize=9)
        return fig
    return build


BY = "xShots prevented above expected per 90, "
CHARTS = {"01_xshots_by_action": by_action, "02_xshots_by_ball": by_ball, "03_keepers_2025_26": keepers, "04_keepers_career": keepers_career,
          "05_profiles_2025_26": profiles, "06_what_repeats": repeats, "07_test_calibration": calibration, "08_where_on_the_pitch": pitch_map,
          "09_through_ball_starts": through_map,
          "10_total_2026_27": leaderboard("2026-2027", "total", "xPrevention so far this season", BY + "matches up to 13 December 2026"),
          "11_crosses_2025_26": leaderboard(LAST, "crosses", "Crosses", BY + "open-play crosses and pull-backs"),
          "12_set_pieces_2025_26": leaderboard(LAST, "set_pieces", "Set pieces", BY + "corners, free kicks and throw-ins"),
          "13_through_balls_2025_26": leaderboard(LAST, "through_balls", "Through balls", BY + "through balls only"),
          "14_deep_forward_balls_2025_26": leaderboard(LAST, "deep_forward_balls", "Deep forward balls", BY + "forward passes from outside the final third"),
          "15_other_and_loose_2025_26": leaderboard(LAST, "ground_and_loose", "Other and loose balls", BY + "other final-third passes, take-ons, loose touches"),
          "16_replacement_2025_26": replacement("season", 900, "Eredivisie 2025/26 | Goalkeepers, 900+ minutes", "Shots prevented above replacement", "Season total, saves and passing excluded"),
          "17_replacement_career": replacement("career", 9000, f"{SPAN} | Goalkeepers, 9,000+ minutes", "A decade of value above replacement", "Total since 2016/17, saves and passing excluded")}
if __name__ == "__main__":
    pick = [q for q in sys.argv[1:] if not q.startswith("--")] or list(CHARTS)
    for n in pick:
        render_all(CHARTS[n], n, OUT, themes=["Fog"] if "--fog" in sys.argv else None)
        print("rendered", n, flush=True)
