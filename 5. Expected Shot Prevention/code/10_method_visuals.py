"""xPrevention 1.2 step 10: visuals that explain the method (article sections 4 and 5) -> Visuals/<Theme>/

30_when_keepers_come    how often an average keeper takes a ball, by where it was played from
31_when_it_is_dangerous chance of a shot if the ball is left alone, by where it was played from
32_ten_seconds          shots per second after a ball, taken against left alone
33_range_and_choice     going for more balls against picking a better action
34_hidden_matches       every match, and the ones kept apart for testing
35_end_point            why the end point of a cross gives the answer away
36_similar_balls        balls left alone look like balls taken once they are weighted

    python3 10_method_visuals.py [name ...] [--themes Navy,Fog]
    python3 10_method_visuals.py --prepare        shots per second -> data/shots_by_second.csv
"""
import importlib
import sys
from functools import lru_cache
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle

il = importlib.import_module("08_illustrated")
b = il.base
D, SPAN, bold = b.D, b.SPAN, b.bold


def prepare():
    o = importlib.import_module("02_opportunities")
    ev = o.load_events(); sh = o.shot_table(ev)
    k = pd.read_parquet(D / "opportunities.parquet", columns=["row", "match_id", "period", "team_id", "took"])
    k = k.merge(pd.read_parquet(D / "nuisance.parquet")[["row", "e"]], on="row")
    k["t"] = ev.t.reindex(k.row).values                       # row is the index of the event table
    k = k[k.e.between(.01, .99)].reset_index(drop=True)
    T, w, out = (k.took == 1).values, np.where(k.took == 1, 1 - k.e, k.e), []
    for sec in range(16):
        y = o.outcome(k, sh, "team_id", sec)
        out.append((sec, np.average(y[~T], weights=w[~T]) * 100, np.average(y[T], weights=w[T]) * 100))
    pd.DataFrame(out, columns=["sec", "left", "taken"]).to_csv(D / "shots_by_second.csv", index=False)


def head(ax, fx, fy, s, x, y, t, u):
    bold(ax.text(fx(x), fy(y + .22), t, transform=ax.transAxes, fontsize=12.5, color=s.INK, family=s.SANS), .5)
    ax.text(fx(x), fy(y), u, transform=ax.transAxes, fontsize=9, color=s.MUTED, family=s.SANS)


def tiles(col, title, sub, note):
    def build(s):
        d = il.balls()
        W, H = 9.0, 9.0
        fig, ax, fx, fy = b.frame(s, SPAN, title, sub, W, H, [note, "Zones: where the opponent played the ball. The keeper defends the goal at the top."])
        a, p, h = il.pitch(fig, s, fx, fy, .75, 1.35, 7.5, 50)
        cm = LinearSegmentedColormap.from_list("m", [s.CANVAS, s.CORAL])
        xe, ye = np.linspace(50, 100, 7), np.array([0, 21.1, 36.8, 63.2, 78.9, 100])
        z = d.groupby([pd.cut(d.o_x, xe, labels=False, include_lowest=True), pd.cut(d.y, ye, labels=False, include_lowest=True)])[col].agg(["mean", "size"])
        for (i, j), r in z.iterrows():
            i, j = int(i), int(j)
            c = cm(r["mean"] / z["mean"].max())
            a.fill_between([ye[j], ye[j + 1]], xe[i], xe[i + 1], color=c, lw=0, zorder=0)
            p.text((xe[i] + xe[i + 1]) / 2, (ye[j] + ye[j + 1]) / 2, f"{r['mean']:.0%}", ax=a, ha="center", va="center", fontsize=12, family=s.SANS,
                   color=b.readable(s, c), zorder=6)
        print(title, z["size"].min(), "balls in the smallest zone")
        return fig
    return build


def seconds(s):
    d = pd.read_csv(D / "shots_by_second.csv")
    W, H = 11.0, 8.0
    fig, ax, fx, fy = b.frame(s, SPAN, "Ten seconds after the ball", "Shots by the opponent per 100 balls, counted second by second", W, H,
                              ["Balls left alone are weighted to look like the balls keepers take. A shot is counted once, at the first second it happens."])
    a = b.panel(fig, s, fx, fy, 1.0, 1.75, 9.2, 4.1, "y")
    a.fill_between(d.sec, d.taken, d.left, where=d.sec <= 10, color=s.CORAL, alpha=.16, lw=0)
    a.plot(d.sec, d.left, color=s.INK, lw=2.4); a.plot(d.sec, d.taken, color=s.CORAL, lw=2.4)
    r = d[d.sec == 10].iloc[0]
    a.annotate("", (10, r.left), (10, r.taken), arrowprops=dict(arrowstyle="<->", color=s.INK, lw=1.2, shrinkA=2, shrinkB=2))
    a.scatter([10, 10], [r.left, r.taken], s=46, color=[s.INK, s.CORAL], zorder=5)
    a.text(9.75, (r.left + r.taken) / 2, f"{r.left - r.taken:.0f}", ha="right", va="center", fontsize=34, family=s.SERIF, color=s.CORAL)
    a.text(8.35, (r.left + r.taken) / 2, "shots prevented\nper 100 balls", ha="right", va="center", fontsize=9.6, family=s.SANS, color=s.INK, linespacing=1.4)
    for v, t, c in ((d.left.iloc[-1], "Left alone", s.INK), (d.taken.iloc[-1], "Taken", s.CORAL)):
        bold(a.text(15, v + .7, t, ha="right", fontsize=11, color=c, family=s.SANS), .4)
    a.set_xlim(0, 15.2); a.set_ylim(0, 19); a.set_xticks([0, 5, 10, 15]); a.set_yticks([0, 5, 10, 15]); a.set_xlabel("Seconds after the ball was played", color=s.MUTED, fontsize=9.4)
    return fig


def range_choice(s):
    q = b.cur
    W, H = 10.0, 9.6
    fig, ax, fx, fy = b.frame(s, "Eredivisie 2025/26 | Goalkeepers, 900+ minutes", "More balls, or better actions?", "The two parts of the score, in xShots prevented per 90 against an average keeper", W, H,
                              ["Range: going for more or fewer balls than average. Choice: picking a better or worse action, such as a claim instead of a punch.",
                               "Both axes have the same scale, so the spread can be compared directly. Scores without shrinkage or interval."])
    a = b.panel(fig, s, fx, fy, 1.05, 1.8, 8.2, 5.65, "both")
    m = .32; my = m * 5.65 / 8.2
    a.axhline(0, color=s.MUTED, lw=1, ls=(0, (3, 3))); a.axvline(0, color=s.MUTED, lw=1, ls=(0, (3, 3)))
    a.scatter(q.range_p90, q.choice_p90, s=70, color=s.INK, alpha=.6, edgecolor=s.CANVAS, lw=.8, zorder=4)
    k = q.loc[[q.range_p90.idxmax(), q.range_p90.nlargest(2).index[1], q.range_p90.idxmin(), q.choice_p90.idxmax(), q.choice_p90.idxmin()]].drop_duplicates("gk_id" if "gk_id" in q else "name")
    a.scatter(k.range_p90, k.choice_p90, s=96, color=s.CORAL, edgecolor=s.CANVAS, lw=.8, zorder=5)
    for r in k.itertuples():
        up = r.choice_p90 >= 0
        a.annotate(r.name, (r.range_p90, r.choice_p90), (0, 11 if up else -11), textcoords="offset points", ha="center", va="bottom" if up else "top", fontsize=9.4, color=s.INK, family=s.SANS, zorder=6)
    a.set_xlim(-m, m); a.set_ylim(-my, my)
    a.set_xlabel("Range", color=s.MUTED, fontsize=10); a.set_ylabel("Choice", color=s.MUTED, fontsize=10)
    return fig


def hidden(s):
    d = pd.read_csv(D / "split.csv").sort_values("match_id")            # match_id starts with the date
    o = pd.read_parquet(D / "opportunities.parquet", columns=["match_id", "season"]).drop_duplicates()
    d = d.merge(o, on="match_id")
    n, k = len(d), int(d.test.sum())
    W, H, cols = 11.5, 10.6, 78
    fig, ax, fx, fy = b.frame(s, SPAN, "The matches the model never saw", f"Every dot is a match. {k} of {n:,} were hidden before training", W, H,
                              ["Matches run from left to right, then down, in order of date. The 2026/27 season runs up to 13 December 2026.",
                               "The hidden matches were picked at random, whole matches at a time."])
    w = 9.0; step = w / cols; top = H - 2.45
    for i, (season, g) in enumerate(d.groupby("season")):
        y = top - i * .62
        a = fig.add_axes([fx(1.75), fy(y - 4 * step + step / 2), fx(w), fy(4 * step)]); a.set_xlim(-.5, cols - .5); a.set_ylim(3.5, -.5); a.axis("off")
        j = np.arange(len(g)); t = g.test.values == 1
        for sel, c, al, r in ((~t, s.INK, .28, .33), (t, s.CORAL, 1, .42)):
            for u in j[sel]:
                a.add_patch(Circle((u % cols, u // cols), r, facecolor=c, alpha=al, edgecolor="none"))
        ax.text(fx(.6), fy(y - 1.5 * step), f"{season[:4]}/{season[-2:]}", transform=ax.transAxes, va="center", fontsize=10.4, color=s.INK, family=s.SANS)
    return fig


def end_point(s):
    d = pd.read_parquet(D / "opportunities.parquet", columns=["origin", "took", "post_end_x", "post_end_y"])
    d = d[d.origin == "cross"]
    W, H, N = 11.4, 7.6, 700
    fig, ax, fx, fy = b.frame(s, SPAN, "Why the end point gives it away", "Where open-play crosses ended in the data", W, H,
                              [f"{N} random crosses of each. For a cross the keeper takes, the recorded end point is roughly where the keeper took it.",
                               "The model never sees the end point, only where the ball came from and its direction."])
    for i, (t, name, c) in enumerate(((0, "Left alone", s.INK), (1, "Taken by the keeper", s.CORAL))):
        x0 = .6 + i * 5.3
        q = d[d.took == t]; near = ((q.post_end_x > 94.2) & q.post_end_y.between(36.8, 63.2)).mean()
        a, p, h = il.pitch(fig, s, fx, fy, x0, 1.75, 4.9, 66)
        z = q.sample(N, random_state=7)
        p.scatter(z.post_end_x, z.post_end_y, ax=a, s=13, color=c, alpha=.5, edgecolor="none", zorder=4)
        head(ax, fx, fy, s, x0 + .06, 1.75 + h + .14, name, f"{near:.0%} ended in the six-yard box")
    return fig


@lru_cache
def shares():
    d = pd.read_parquet(D / "opportunities.parquet", columns=["row", "took", "origin", "q_chipped", "aim_miss", "o_x"])
    d = d.merge(pd.read_parquet(D / "nuisance.parquet")[["row", "e"]], on="row"); d = d[d.e.between(.01, .99)]
    F = {"Chipped": d.q_chipped == 1, "Heading for the goal area": d.aim_miss < 9.16, "Open-play cross": d.origin == "cross",
         "Corner or free kick": d.origin == "set_piece_delivery", "Played from the opponent's own half": d.o_x < 50}
    t, w = d.took == 1, np.where(d.took == 1, 1 - d.e, d.e)
    out = pd.DataFrame({k: (np.average(v[t], weights=w[t]), v[~t].mean(), np.average(v[~t], weights=w[~t])) for k, v in F.items()}, index=["taken", "left", "weighted"]).T * 100
    print(out.round(1)); return out


def similar(s):
    q = shares()
    W, H = 11.4, 7.9
    fig, ax, fx, fy = b.frame(s, SPAN, "Comparing like with like", "Share of balls of each kind, before and after weighting", W, H,
                              ["Weighted: a ball left alone counts more if it looks like the balls keepers take. Groups can overlap, so they do not add up to 100%.",
                               "Balls taken are weighted too, in the same way. Only balls that keepers sometimes take and sometimes leave."])
    bot, h = 1.85, 3.55
    a = b.panel(fig, s, fx, fy, 3.9, bot, 6.7, h)
    n = len(q)
    for y, (k, r) in zip(range(n - 1, -1, -1), q.iterrows()):
        a.plot([r.left, r.weighted], [y, y], color=s.MUTED, lw=1.6, zorder=2)
        a.scatter(r.left, y, s=110, facecolor=s.CANVAS, edgecolor=s.INK, lw=1.5, zorder=3)
        a.scatter(r.taken, y, s=330, facecolor="none", edgecolor=s.CORAL, lw=2.2, zorder=4)
        a.scatter(r.weighted, y, s=110, color=s.INK, zorder=5)
        bold(ax.text(fx(.6), fy(bot + (y + .6) / (n + .2) * h), k, transform=ax.transAxes, va="center", fontsize=10.6, color=s.INK, family=s.SANS), .4)
    a.set_ylim(-.6, n - .4); a.set_xlim(0, q.values.max() * 1.1); a.set_yticks([]); a.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    k = fig.add_axes([fx(.6), fy(5.62), fx(10), fy(.4)]); k.set_xlim(0, 10); k.set_ylim(0, .4); k.axis("off")
    for x, u, kw in ((.12, "Taken by keepers", dict(s=230, facecolor="none", edgecolor=s.CORAL, lw=2)), (2.6, "Left alone, as they are", dict(s=90, facecolor=s.CANVAS, edgecolor=s.INK, lw=1.4)),
                     (5.4, "Left alone, weighted", dict(s=90, color=s.INK))):
        k.scatter(x, .2, **kw); k.text(x + .24, .2, u, va="center", fontsize=9.6, color=s.INK, family=s.SANS)
    return fig


CHARTS = {"30_when_keepers_come": tiles("e", "When does a keeper come?", "How often an average keeper takes the ball", "Average prediction of the model over all balls played from the zone."),
          "31_when_it_is_dangerous": tiles("mu0", "When is it dangerous to stay?", "Chance of an opponent shot within 10 seconds if the keeper leaves the ball", "Average prediction of the model over all balls played from the zone."),
          "32_ten_seconds": seconds, "33_range_and_choice": range_choice, "34_hidden_matches": hidden, "35_end_point": end_point, "36_similar_balls": similar}
if __name__ == "__main__":
    a = sys.argv[1:]
    if "--prepare" in a:
        prepare(); sys.exit()
    themes = a.pop(a.index("--themes") + 1).split(",") if "--themes" in a else None
    for n in [q for q in a if not q.startswith("--")] or list(CHARTS):
        b.render_all(CHARTS[n], n, b.OUT, themes=themes)
        print("rendered", n, flush=True)
