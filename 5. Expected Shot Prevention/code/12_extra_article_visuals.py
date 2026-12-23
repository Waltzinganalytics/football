"""xPrevention 1.2 step 12: five extra article visuals -> Visuals/<Theme>/

40_shot_you_never_see   the same cross twice: a shot in the data, or nothing (illustration)
41_what_counts          the four rules for a goalkeeping action (illustration)
42_one_match            a real match close to the average of all matches
43_two_providers        one keeper, valued on Opta and on IMPECT, per kind of ball
44_what_is_not_seen     the same ball in event data and with the players around it (illustration)

    python3 12_extra_article_visuals.py [name ...] [--themes Navy,Fog]
"""
import importlib
import sys
import pandas as pd
from mplsoccer import Pitch

il = importlib.import_module("08_illustrated")
b = il.base
D, SPAN, bold = b.D, b.SPAN, b.bold
MATCH = "2025-11-30_Telstar 1963 - Feyenoord Rotterdam"
HOME_KEEPER = "R. Koeman"


def frame(s, eyebrow, title, sub, W, H, notes, prov=("opta",)):
    """Same frame as 06, with a free choice of providers. An illustration has no data credit."""
    fig, ax, fx, fy = s.setup_figure(W, H)
    s.draw_masthead(fig, ax, fx, fy, eyebrow, title, sub)
    s.draw_footer(fig, ax, fx, fy, "")
    t = lambda x, v: ax.text(fx(x), fy(.30), v, transform=ax.transAxes, va="center", fontsize=7.4, color=s.MUTED, family=s.SANS)
    if prov:
        b.draw_provider_credit(ax, fx, fy, s, list(prov)); t(1.9 + .75 * (len(prov) - 1), b.CREDIT)
    else:
        t(.6, "Illustration, not real match data")
    for i, n in enumerate(notes[::-1]):
        ax.text(fx(.6), fy(.72 + .2 * i), n, transform=ax.transAxes, fontsize=8.4, color=s.MUTED, family=s.SANS)
    return fig, ax, fx, fy


def writer(ax, fx, fy, s, x0=0):
    return lambda x, y, v, **k: ax.text(fx(x0 + x), fy(y), v, transform=ax.transAxes, **{"family": s.SANS, "color": s.INK, "fontsize": 9.4, **k})


def arrow(p, a, s, x, y, u, v, c=None, dash=False, z=4):
    a.annotate("", (v, u), (y, x), arrowprops=dict(arrowstyle="-|>", mutation_scale=15, color=c or s.INK, lw=1.9, shrinkA=0, shrinkB=0,
                                                 ls=(0, (4, 3)) if dash else "-"), zorder=z)


def keeper(p, a, s, x, y, ring=False):
    if ring:
        p.scatter(x, y, ax=a, s=560, facecolor="none", edgecolor=s.CORAL, linewidth=1.6, zorder=6)
    p.scatter(x, y, ax=a, s=190, color=s.CORAL, zorder=7)


def label(p, a, s, x, y, t, **k):
    p.text(x, y, t, ax=a, **{"ha": "center", "va": "center", "fontsize": 9, "color": s.INK, "family": s.SANS, "zorder": 9,
                              "bbox": dict(facecolor=s.CANVAS, edgecolor="none", pad=1.2), **k})


def never_see(s):
    W, H = 11.0, 6.85
    fig, ax, fx, fy = frame(s, "Why Expected Shot Prevention", "The shot you never see", "The same cross twice, and what is left of it in the data", W, H,
                            ["Shot-stopping models start at the shot. If there is no shot, they have nothing to value."], None)
    cr, at = (91, 14), (90, 55)
    for i, (n, u, v, l) in enumerate((("The keeper stays", "An attacker gets to the cross and shoots", "1 shot", "A shot model can value this"),
                                      ("The keeper comes", "The cross is claimed before the attacker gets there", "0 shots", "A shot model sees nothing"))):
        x0 = .6 + i * 5.2; T = writer(ax, fx, fy, s, x0)
        a, p, h = il.pitch(fig, s, fx, fy, x0, 2.55, 4.6, 72)
        p.scatter(*cr, ax=a, s=90, color=s.INK, zorder=5); label(p, a, s, cr[0] - 3.6, cr[1], "Cross")
        if i == 0:
            arrow(p, a, s, *cr, at[0] + .3, at[1] - 2.2); p.scatter(*at, ax=a, s=150, color=s.INK, zorder=6)
            arrow(p, a, s, at[0] + 1.5, at[1] - .3, 99.7, 53.2, dash=True, z=8); keeper(p, a, s, 97.9, 48.2); label(p, a, s, at[0] - 3.6, at[1], "Attacker")
        else:
            arrow(p, a, s, *cr, 94.6, 47.4); keeper(p, a, s, 94.6, 50.5, True)
            p.scatter(*at, ax=a, s=150, facecolor=s.CANVAS, edgecolor=s.MUTED, linewidth=1.3, zorder=5); label(p, a, s, at[0] - 3.6, at[1], "Attacker", color=s.MUTED)
        bold(T(.06, 2.55 + h + .36, n, fontsize=14), .6); T(.06, 2.55 + h + .13, u, color=s.MUTED)
        T(.06, 1.5, v, fontsize=38, family=s.SERIF, color=s.CORAL if i else s.INK); T(2.05, 1.6, l, fontsize=10.6)
    return fig


def counts(s):
    W, H = 12.0, 7.95
    fig, ax, fx, fy = frame(s, "The data", "When does an action count?", "The four rules for a goalkeeping action in the model", W, H,
                            ["The keeper defends the goal at the top. The shaded area is the final third."], None)
    a, p, h = il.pitch(fig, s, fx, fy, .6, 1.3, 4.55, 30)
    a.axhspan(66.7, 100, xmin=2 / 104, xmax=102 / 104, color=s.CORAL, alpha=.13, lw=0, zorder=0)
    keeper(p, a, s, 95.5, 50, True)
    arrow(p, a, s, 84, 12, 95, 45.3); p.scatter(84, 12, ax=a, s=80, color=s.INK, zorder=5); label(p, a, s, 80.6, 14, "Counts", bbox=None)
    arrow(p, a, s, 42, 60, 91.8, 51.2); p.scatter(42, 60, ax=a, s=80, color=s.INK, zorder=5); label(p, a, s, 38.6, 60, "Counts")
    arrow(p, a, s, 50, 88, 47, 70, c=s.MUTED, dash=True); p.scatter(50, 88, ax=a, s=80, color=s.MUTED, zorder=5); label(p, a, s, 54, 84, "Does not count", color=s.MUTED)
    R = (("The ball came from the right place", "From the final third, or a forward ball\naimed at the box from deeper"),
         ("It answers a ball of the opponent", "Played within the 8 seconds before it"),
         ("No touch by the keeper's own team", "Between the ball and the action"),
         ("No save in between", "And no save in the 3 seconds before it,\nso your own rebound does not count"))
    T = writer(ax, fx, fy, s, 6.0)
    for i, (t, u) in enumerate(R):
        y = 1.3 + h - .42 - i * (h - .55) / 3.55
        T(.42, y - .12, str(i + 1), fontsize=36, family=s.SERIF, color=s.CORAL, ha="right")
        bold(T(.75, y + .1, t, fontsize=12.5), .5); T(.75, y - .07, u, fontsize=10, color=s.MUTED, va="top", linespacing=1.45)
    return fig


def match(s):
    d = il.balls(); q = d[(d.match_id == MATCH) & (d.took == 1)]
    every = d[d.took == 1].groupby("match_id").prevented.agg(["size", "sum"])
    assert len(q) == 12 and q.ax.notna().all() and q.prevented.notna().all(), q[["ax", "prevented"]]
    W, H = 12.0, 9.9
    fig, ax, fx, fy = frame(s, "Telstar v Feyenoord | 30 November 2025", "Shots prevented in one match", "Every ball the two goalkeepers took, sized by the shots prevented", W, H,
                            [b.WIN, f"Average of all {len(every):,} matches from 2016/17: {every['size'].mean():.1f} balls taken and {every['sum'].sum() / len(every):.1f} shots prevented. This match is close to that."])
    h = 5.05; w = h * 1.05 / .68
    a = fig.add_axes([fx((W - w) / 2), fy(2.35), fx(w), fy(h)]); a.set_facecolor(s.CANVAS)
    p = Pitch(pitch_type="opta", line_color=s.MUTED, linewidth=1, line_alpha=.6, pitch_color="none", line_zorder=1); p.draw(ax=a); a.set_aspect("auto"); a.set_xlim(-1.5, 101.5); a.set_ylim(-1.5, 101.5)
    sizes = lambda v: 60 + 2600 * v.clip(lower=0)
    for gid, k in q.groupby("gk_id"):
        left = k.gk_name.iloc[0] == HOME_KEEPER
        x, y = (100 - k.ax, 100 - k.ay) if left else (k.ax, k.ay)
        a.scatter(x, y, s=sizes(k.prevented), color=s.CORAL, alpha=.8, edgecolor=s.CANVAS, lw=.9, zorder=5)
        n = f"{len(k)} balls, {k.prevented.sum():.2f} shots prevented"
        X = (W - w) / 2 + (.08 if left else w - .08); T = writer(ax, fx, fy, s, X)
        bold(T(0, 2.35 + h + .3, f"{k.gk_name.iloc[0]}, {'Telstar' if left else 'Feyenoord'}", fontsize=12, ha="left" if left else "right"), .5)
        T(0, 2.35 + h + .08, n, ha="left" if left else "right", color=s.MUTED)
    T = writer(ax, fx, fy, s, .6)
    T(0, 1.4, f"{len(q)}", fontsize=38, family=s.SERIF); T(.85, 1.52, "balls taken", fontsize=10.6)
    T(2.7, 1.4, f"{q.prevented.sum():.2f}", fontsize=38, family=s.SERIF, color=s.CORAL); T(4.05, 1.52, "shots prevented", fontsize=10.6)
    k = fig.add_axes([fx(6.6), fy(1.3), fx(4.8), fy(.75)]); k.set_xlim(-1.3, 3.5); k.set_ylim(0, .75); k.axis("off")
    k.text(-1.3, .37, "Shots prevented\nwith one ball", va="center", fontsize=9, color=s.MUTED, family=s.SANS, linespacing=1.4)
    for x, v in ((.3, .05), (1.3, .2), (2.45, .4)):
        k.scatter(x, .37, s=sizes(pd.Series([v])), color=s.CORAL, alpha=.8, edgecolor=s.CANVAS); k.text(x + .33, .37, f"{v:.2f}", va="center", fontsize=9, color=s.INK, family=s.SANS)
    return fig


def providers(s):
    c = pd.read_csv(b.ROOT / "IMPECT/data/compare_opta.csv"); r = c[(c.name_opta == "Vasilios Barkas") & (c.season == "2025-2026")].iloc[0]
    L = (("", "Total score"), ("_loose", "Other and loose balls"), ("_set_pieces", "Set pieces"), ("_deep", "Deep forward balls"), ("_crosses", "Crosses"))
    W, H = 11.4, 7.4
    fig, ax, fx, fy = frame(s, "Vasilios Barkas | Eredivisie 2025/26", "One keeper, two providers", "xShots prevented above expected per 90, by kind of ball", W, H,
                            ["The same matches, valued with the same method on Opta and on IMPECT data. 0 is an average keeper.", "The four kinds of balls add up to the total score."], ("opta", "impect"))
    y0, h = 1.6, 3.75
    a = b.panel(fig, s, fx, fy, 3.2, y0, 7.4, h)
    a.axvline(0, color=s.MUTED, ls=(0, (3, 3)), lw=1)
    for y, (k, l) in zip((4.3, 3, 2, 1, 0), L):
        o, i = r[f"pae{k}_opta"], r[f"pae{k}_impect"]; hot = k in ("", "_loose")
        a.plot([o, i], [y, y], color=s.CORAL if hot else s.MUTED, lw=3, alpha=.55, zorder=2, solid_capstyle="round")
        a.scatter(o, y, s=130, facecolor=s.CANVAS, edgecolor=s.INK, lw=2, zorder=4); a.scatter(i, y, s=140, color=s.CORAL, edgecolor=s.CANVAS, lw=.8, zorder=5)
        for v, w, ha in ((min(o, i), -.005, "right"), (max(o, i), .005, "left")):
            a.text(v + w, y, f"{v:+.2f}" if abs(v) >= .005 else "0.00", ha=ha, va="center", fontsize=10.2, color=s.INK, family=s.SANS)
        t = writer(ax, fx, fy, s)(.6, y0 + (y + .6) / 5.6 * h, l, va="center", fontsize=11.4)
        if k == "":
            bold(t, .5)
    a.axhline(3.65, color=s.HAIR, lw=1); a.set_ylim(-.6, 5); a.set_xlim(-.05, .18); a.set_yticks([]); a.set_xticks([0, .05, .1, .15])
    T = writer(ax, fx, fy, s); m = fig.add_axes([fx(3.2), fy(y0 + h + .12), fx(5), fy(.3)]); m.set_xlim(0, 5); m.set_ylim(0, .3); m.axis("off")
    m.scatter(.12, .15, s=100, facecolor=s.CANVAS, edgecolor=s.INK, lw=2); m.text(.32, .15, "Opta", va="center", fontsize=10.4, color=s.INK, family=s.SANS)
    m.scatter(1.32, .15, s=110, color=s.CORAL); m.text(1.52, .15, "IMPECT", va="center", fontsize=10.4, color=s.INK, family=s.SANS)
    return fig


def not_seen(s):
    W, H = 11.0, 8.7
    fig, ax, fx, fy = frame(s, "The limits of event data", "What the model cannot see", "The same long ball in event data, and with the players around it", W, H,
                            ["Event data has the ball and the player on it. Tracking data has the position of every player."], None)
    o, e = (48, 38), (82, 47)
    away = [(76.5, 35), (62, 74), (58, 16), (52, 58)]; own = [(68, 50), (67, 30), (69, 66), (72, 82), (57, 44)]
    for i, (n, u, v) in enumerate((("What the data has", "The ball and the keeper's action", "Just another long ball"), ("What is happening", "An attacker is through on goal", "A big chance, if the keeper stays"))):
        x0 = .6 + i * 5.2; T = writer(ax, fx, fy, s, x0)
        a, p, h = il.pitch(fig, s, fx, fy, x0, 1.95, 4.6, 40)
        arrow(p, a, s, *o, e[0] - .8, e[1] - .4); p.scatter(*o, ax=a, s=110, color=s.INK, zorder=5); keeper(p, a, s, e[0] + 1.6, e[1] + .8, True)
        label(p, a, s, e[0] + 6.2, e[1] + .8, "Keeper"); label(p, a, s, o[0] - 3.4, o[1], "Pass")
        if i:
            p.scatter([q[0] for q in away], [q[1] for q in away], ax=a, s=130, color=s.INK, zorder=5)
            p.scatter([q[0] for q in own], [q[1] for q in own], ax=a, s=130, facecolor=s.CANVAS, edgecolor=s.CORAL, linewidth=1.8, zorder=5)
            label(p, a, s, away[0][0], away[0][1] - 11.5, "Attacker")
            label(p, a, s, own[2][0] - 3.4, own[2][1], "Defenders")
        bold(T(.06, 1.95 + h + .36, n, fontsize=14), .6); T(.06, 1.95 + h + .13, u, color=s.MUTED)
        T(.06, 1.42, v, fontsize=17, family=s.SERIF, color=s.CORAL if i else s.INK)
    return fig


CHARTS = {"40_shot_you_never_see": never_see, "41_what_counts": counts, "42_one_match": match, "43_two_providers": providers, "44_what_is_not_seen": not_seen}
if __name__ == "__main__":
    a = sys.argv[1:]; themes = a.pop(a.index("--themes") + 1).split(",") if "--themes" in a else None
    for n in [q for q in a if not q.startswith("--")] or list(CHARTS):
        b.render_all(CHARTS[n], n, b.OUT, themes=themes); print("rendered", n, flush=True)
