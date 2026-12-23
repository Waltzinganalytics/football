"""xPrevention 1.2 step 11: last article visuals -> Visuals/<Theme>/

37_through_ball_trap    the same balls valued with and without Opta's through-ball tag, and by IMPECT
38_what_repeats_article what repeats, final model only (06 also shows the older versions)
39_season_by_season     one keeper's score in every season

    python3 11_article_visuals.py [name ...] [--themes Navy,Fog]
"""
import importlib
import sys
import pandas as pd
from wa_elements import wa_interval

b = importlib.import_module("06_charts")
D, SPAN, bold = b.D, b.SPAN, b.bold


def trap(s):
    V = (("Opta, with the tag", 51, "First version of the model"), ("IMPECT", 16, "Never had the tag"), ("Opta, without the tag", 15, "The model in this article"))
    W, H = 11.0, 6.9
    credit = b.draw_provider_credit
    b.draw_provider_credit = lambda ax, fx, fy, s, _: credit(ax, fx, fy, s, ["opta", "impect"])
    fig, ax, fx, fy = b.frame(s, "Eredivisie 2024/25 and 2025/26 | 366 through balls taken", "The through-ball trap", "Shots prevented per 100 balls, for the same balls", W, H,
                              ["Through balls as tagged by Opta. A completed ball with this tag is followed by a shot 74% of the time."])
    b.draw_provider_credit = credit
    a = b.panel(fig, s, fx, fy, 3.7, 1.35, 6.5, 3.45)
    for y, (n, v, u) in zip((2, 1, 0), V):
        a.barh(y, v, height=.5, color=s.CORAL if y == 2 else s.INK, alpha=1 if y == 2 else .75)
        a.text(v + 1, y, str(v), va="center", fontsize=24, family=s.SERIF, color=s.CORAL if y == 2 else s.INK)
        yy = 1.35 + (y + .6) / 3.2 * 3.45
        bold(ax.text(fx(.6), fy(yy + .1), n, transform=ax.transAxes, va="center", fontsize=11.5, color=s.INK, family=s.SANS), .45)
        ax.text(fx(.6), fy(yy - .15), u, transform=ax.transAxes, va="center", fontsize=9, color=s.MUTED, family=s.SANS)
    a.set_ylim(-.6, 2.6); a.set_xlim(0, 60); a.set_yticks([])
    return fig


def repeats(s):
    q = pd.DataFrame(b.rep["reliability"]).set_index("metric")
    L = [("pae", "Total score"), ("pae_crosses", "Crosses"), ("pae_set_pieces", "Set pieces"), ("pae_deep_forward_balls", "Deep forward balls"), ("pae_ground_and_loose", "Other and loose balls")]
    W, H = 11.4, 7.0
    fig, ax, fx, fy = b.frame(s, SPAN, "What repeats, and what does not", "Correlation of each score with itself, xShots prevented above expected per 90", W, H,
                              [f"Within a season: odd against even matches, {b.rep['split_half_n']} keeper-seasons. Year to year: {b.rep['year_to_year_n']} consecutive pairs, 900+ minutes each.",
                               "0 means no link, 1 means a perfect link. Bars show 95% intervals."])
    n, bot, h = len(L), 1.65, 2.85
    for x0, k, t in ((3.2, "split_half", "Within a season"), (7.2, "year_to_year", "Year to year")):
        a = b.panel(fig, s, fx, fy, x0, bot, 3.6, h)
        for y, (m, _) in zip(range(n - 1, -1, -1), L):
            v, (lo, hi) = q.loc[m, k], q.loc[m, k + "_ci"]
            wa_interval(a, s, y, v, lo, hi, highlight=m == "pae")
            a.text(.95, y, f"{v:.2f}", ha="right", va="center", fontsize=9.6, color=s.INK, family=s.SANS)
        a.axvline(0, color=s.MUTED, ls=(0, (3, 3)), lw=1); a.set_xlim(-.18, .97); a.set_ylim(-.6, n - .4); a.set_yticks([])
        bold(ax.text(fx(x0), fy(bot + h + .18), t, transform=ax.transAxes, fontsize=12, color=s.INK, family=s.SANS))
    for y, (_, l) in zip(range(n - 1, -1, -1), L):
        ax.text(fx(.6), fy(bot + (y + .6) / (n + .2) * h), l, transform=ax.transAxes, va="center", fontsize=10.6, color=s.INK, family=s.SANS)
    return fig


def seasons(s):
    d = pd.read_csv(D / "gk_season.csv"); d = d[(d.name == "E. Vaessen") & d.qualified].sort_values("season")
    W, H = 11.0, 7.6
    fig, ax, fx, fy = b.frame(s, "E. Vaessen | Eredivisie", "One keeper, seven seasons", "xShots prevented above expected per 90, by season", W, H,
                              ["Dot and bar: score with 95% interval" + (", coral if the whole interval is above zero" if s.CORAL != s.INK else "") + ". Seasons with 900+ minutes.",
                               f"2026/27 runs up to 13 December 2026 ({d.minutes.iloc[-1]:,.0f} minutes)."])
    a = b.panel(fig, s, fx, fy, 1.0, 1.75, 9.3, 3.75, "y")
    a.axhline(0, color=s.MUTED, ls=(0, (3, 3)), lw=1)
    for i, r in enumerate(d.itertuples()):
        c = s.CORAL if r.pae_p90_lo > 0 else s.INK
        a.plot([i, i], [r.pae_p90_lo, r.pae_p90_hi], color=c, lw=2, alpha=.8, solid_capstyle="round"); a.scatter(i, r.pae_p90, s=95, color=c, zorder=4)
        a.text(i + .13, r.pae_p90 + (.03 if abs(r.pae_p90) < .03 else 0), f"{r.pae_p90:+.2f}", va="center", fontsize=10.4, color=s.INK, family=s.SANS)
    a.text(6.62, .012, "average keeper", ha="right", va="bottom", fontsize=8.4, color=s.MUTED, family=s.SANS)
    a.set_xticks(range(len(d)), [f"{x[:4]}/{x[-2:]}" for x in d.season]); a.set_xlim(-.4, len(d) - .35)
    return fig


CHARTS = {"37_through_ball_trap": trap, "38_what_repeats_article": repeats, "39_season_by_season": seasons}
if __name__ == "__main__":
    a = sys.argv[1:]; themes = a.pop(a.index("--themes") + 1).split(",") if "--themes" in a else None
    for n in [q for q in a if not q.startswith("--")] or list(CHARTS):
        b.render_all(CHARTS[n], n, b.OUT, themes=themes); print("rendered", n, flush=True)
