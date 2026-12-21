import numpy as np, pandas as pd, matplotlib.pyplot as plt, matplotlib.patheffects as pe, textwrap
from matplotlib.patches import Rectangle, FancyBboxPatch
from wa_all import render_all
from wa_providers import draw_provider_credit
from wa_elements import draw_pscore, format_p
from metrics import METRICS, T5

G = pd.read_csv("mls_vs_t5_gaps.csv"); L = pd.read_csv("league_values.csv")
C = pd.read_csv("club_values.csv"); S = pd.read_csv("season_trend.csv")
OUT = "charts"
NOTE = "Team-match Opta events, 60 sampled matches per league-season. MLS 2022-2026, Top 5 2022/23-2026/27 (26/27 to early December)."
B = lambda c, w=0.45: [pe.withStroke(linewidth=w, foreground=c)]


def frame(s, w, h, eyebrow, title, sub, note=NOTE):
    fig, ax, fx, fy = s.setup_figure(w, h)
    s.draw_masthead(fig, ax, fx, fy, eyebrow, title, sub)
    s.draw_footer(fig, ax, fx, fy, "")
    draw_provider_credit(ax, fx, fy, s, ["opta"])
    if note:
        ax.text(fx(0.5), fy(0.68), note, transform=ax.transAxes, fontsize=7.4, color=s.MUTED, family=s.SANS, va="center")
    return fig, ax, fx, fy


def data_ax(fig, s, fx, fy, l, b, r, t):
    a = fig.add_axes([fx(l), fy(b), 1 - fx(l) - fx(r), 1 - fy(t) - fy(b)])
    a.set_facecolor("none")
    for sp in a.spines.values(): sp.set_visible(False)
    a.tick_params(colors=s.MUTED, labelsize=8.5, length=0)
    return a


# ------------------------------------------------------------------ 1. gap chart
def gap_chart(s):
    W, H = 11.5, 8.6
    fig, ax, fx, fy = frame(s, W, H, "MLS vs Top 5 leagues  ·  out of possession",
                            "Where MLS defending sits against the Top 5",
                            "MLS league average vs the Top 5 average, signed so right = better. Lines = 90% interval. Band = spread of the five leagues.")
    a = data_ax(fig, s, fx, fy, 4.3, 1.0, 1.6, 1.85)
    rows, y = [], 0
    for grp in ["Intensity", "Commitment", "Awareness"]:
        rows.append(("hdr", grp, y)); y += 0.85
        for k, lab, g, hib in [m for m in METRICS if m[2] == grp]:
            rows.append(("m", k, y)); y += 1
        y += 0.35
    a.set_ylim(y - 0.2, -0.6)
    sign = lambda hib: 1 if hib else -1
    lo_all, hi_all = [], []
    for kind, k, yy in rows:
        if kind == "hdr":
            a.text(-0.012, yy, k.upper(), transform=a.get_yaxis_transform(), ha="right", va="center", fontsize=9.5,
                   color=s.CORAL, family=s.SANS, path_effects=B(s.CORAL, 0.5))
            continue
        r = G[G.metric == k].iloc[0]; sg = sign(r.higher_better); t5 = r.t5
        lv = L[(L.metric == k) & L.lg.isin(T5)].set_index("lg").value
        rel = sg * 100 * (lv / t5 - 1)
        a.add_patch(Rectangle((rel.min(), yy - 0.26), rel.max() - rel.min(), 0.52, color=s.HAIR, lw=0, zorder=1))
        a.scatter(rel, [yy] * 5, s=14, color=s.MUTED2, zorder=2, lw=0)
        v = sg * r.pct_diff
        ci = sorted([sg * 100 * r.diff_lo / t5, sg * 100 * r.diff_hi / t5])
        sig = r.p < 0.05
        col = (s.CORAL if v < 0 else s.INK) if sig else s.MUTED
        a.plot(ci, [yy, yy], color=col, lw=2.2, solid_capstyle="round", zorder=3)
        if sig:
            a.scatter([v], [yy], s=70, color=col, zorder=4, lw=0)
        else:
            a.scatter([v], [yy], s=62, facecolor=s.CANVAS, edgecolor=s.MUTED, zorder=4, lw=1.6)
        lo_all += [rel.min(), ci[0]]; hi_all += [rel.max(), ci[1]]
        a.text(-0.012, yy, r.label, transform=a.get_yaxis_transform(), ha="right", va="center",
               fontsize=9, color=s.INK, family=s.SANS)
        fmt = "{:.1f}" if abs(r.mls) < 50 else "{:.0f}"
        a.text(1.02, yy, f"{v:+.1f}%", transform=a.get_yaxis_transform(), ha="left", va="center", fontsize=9.5,
               color=col, family=s.SANS, path_effects=B(col, 0.4))
        a.text(1.115, yy, format_p(r.p), transform=a.get_yaxis_transform(), ha="left", va="center", fontsize=8.2,
               color=s.MUTED, family=s.SANS)
    m = max(abs(min(lo_all)), abs(max(hi_all))) * 1.15
    a.set_xlim(-m, m); a.set_yticks([])
    a.axvline(0, color=s.MUTED, lw=1, zorder=1)
    a.grid(axis="x", color=s.HAIR, lw=0.6); a.set_axisbelow(True)
    a.xaxis.set_major_formatter(lambda x, _: f"{x:+.0f}%")
    a.text(0.0, 1.01, "WORSE THAN TOP 5", transform=a.transAxes, fontsize=8, color=s.MUTED, family=s.SANS)
    a.text(1.0, 1.01, "BETTER THAN TOP 5", transform=a.transAxes, ha="right", fontsize=8, color=s.MUTED, family=s.SANS)
    a.text(1.02, 1.03, "GAP", transform=a.transAxes, fontsize=7.5, color=s.MUTED, family=s.SANS, path_effects=B(s.MUTED, 0.3))
    a.text(1.115, 1.03, "P", transform=a.transAxes, fontsize=7.5, color=s.MUTED, family=s.SANS, path_effects=B(s.MUTED, 0.3))
    # legend
    ly = 1 - fy(1.62); lx = fx(0.6)
    items = [("dot", s.CORAL, "MLS significantly worse"), ("dot", s.INK, "MLS significantly better"),
             ("ring", s.MUTED, "no significant gap (p ≥ .05)"), ("band", s.HAIR, "Top 5 leagues (dots) and their range")]
    x = lx
    for kind, c, t in items:
        if kind == "dot": ax.scatter([x], [ly], s=55, color=c, transform=ax.transAxes, lw=0)
        elif kind == "ring": ax.scatter([x], [ly], s=50, facecolor=s.CANVAS, edgecolor=c, lw=1.5, transform=ax.transAxes)
        else:
            ax.add_patch(Rectangle((x - fx(0.12), ly - fy(0.07)), fx(0.3), fy(0.14), color=c, transform=ax.transAxes, lw=0))
            ax.scatter([x - fx(0.05), x + fx(0.11)], [ly, ly], s=10, color=s.MUTED2, transform=ax.transAxes, lw=0)
            x += fx(0.12)
        tt = ax.text(x + fx(0.14), ly, t, transform=ax.transAxes, va="center", fontsize=8, color=s.INK, family=s.SANS)
        fig.canvas.draw(); x = tt.get_window_extent().x1 / fig.bbox.width + fx(0.4)

    return fig


# ------------------------------------------------------------------ 2. PPDA trend
def ppda_trend(s):
    W, H = 10.5, 6.6
    fig, ax, fx, fy = frame(s, W, H, "Pressing intensity  ·  PPDA by season",
                            "MLS pressing sits inside the Top 5 range",
                            "Opponent passes in their own 60% per defensive action. Lower = more intense. Season = MLS year / Top 5 season starting that year.")
    a = data_ax(fig, s, fx, fy, 0.9, 1.15, 2.0, 1.8)
    T = S[S.lg.isin(T5)].pivot(index="syear", columns="lg", values="ppda")
    a.fill_between(T.index, T.min(1), T.max(1), color=s.HAIR, lw=0, zorder=1)
    ends = {lg: T[lg].iloc[-1] for lg in T5}; ends["Top 5 average"] = T.mean(1).iloc[-1]
    m = S[S.lg == "MLS"].set_index("syear").ppda; ends["MLS"] = m.iloc[-1]
    order = sorted(ends, key=ends.get); pos = {}; last = -9
    for k in order:
        pos[k] = max(ends[k], last + 0.13); last = pos[k]
    for lg in T5:
        a.plot(T.index, T[lg], color=s.MUTED2, lw=1.1, zorder=2)
    a.plot(T.index, T.mean(1), color=s.INK, lw=1.6, ls=(0, (4, 3)), zorder=3)
    # MLS 90% interval per season (bootstrap over matches)
    from metrics import load
    d = load(); d = d[d.lg == "MLS"]; rng = np.random.default_rng(3); lo, hi = [], []
    for sy in m.index:
        g = d[d.syear == sy].groupby("file")[["opp_pass_zone", "def_zone"]].sum()
        bs = [(lambda x: x.opp_pass_zone.sum() / x.def_zone.sum())(g.iloc[rng.integers(0, len(g), len(g))]) for _ in range(1000)]
        lo.append(np.quantile(bs, .05)); hi.append(np.quantile(bs, .95))
    a.fill_between(m.index, lo, hi, color=s.CORAL, alpha=0.16, lw=0, zorder=2)
    a.plot(m.index, m, color=s.CORAL, lw=2.8, zorder=4, marker="o", ms=6)
    for k, yv in pos.items():
        c = s.CORAL if k == "MLS" else (s.INK if k == "Top 5 average" else s.MUTED)
        a.text(T.index[-1] + 0.08, yv, k, fontsize=9.5 if k == "MLS" else 7.8, color=c, va="center", family=s.SANS,
               path_effects=B(c, 0.6) if k == "MLS" else None)
    a.text(0.99, 0.02, "Shaded coral = MLS 90% interval", transform=a.transAxes, ha="right", fontsize=7.6, color=s.MUTED, family=s.SANS)
    a.invert_yaxis()
    a.set_xticks(T.index); a.set_xticklabels([f"{y}\n{y % 100:02d}/{(y + 1) % 100:02d}" for y in T.index])
    a.set_xlim(T.index[0] - 0.15, T.index[-1] + 0.15)
    a.grid(axis="y", color=s.HAIR, lw=0.6); a.set_axisbelow(True)
    a.text(-0.06, 1.02, "MORE INTENSE", transform=a.transAxes, fontsize=8, color=s.MUTED, family=s.SANS)
    return fig


# ------------------------------------------------------------------ 3. club readiness
def club_ready(s):
    W, H = 10.5, 10.2
    fig, ax, fx, fy = frame(s, W, H, "Top 5 readiness index  ·  MLS clubs",
                            "Which MLS clubs already defend like a Top 5 side",
                            "Mean z-score of the nine metrics vs Top 5 clubs (intensity, commitment, awareness equally weighted). 0 = average Top 5 club.",
                            note=NOTE + " Clubs pool every sampled season, 12+ matches.")
    a = data_ax(fig, s, fx, fy, 2.9, 1.15, 1.0, 1.85)
    t = C[C.lg.isin(T5)].idx_all; q10, q25, q50, q75 = t.quantile([.1, .25, .5, .75])
    m = C[C.lg == "MLS"].sort_values("idx_all")
    y = np.arange(len(m))
    a.axvspan(q25, q75, color=s.HAIR, lw=0, zorder=0)
    a.axvline(q50, color=s.MUTED, lw=1, zorder=1); a.axvline(q10, color=s.MUTED2, lw=0.9, ls=(0, (3, 3)), zorder=1)
    clears = m.idx_all >= q25
    a.barh(y, m.idx_all, height=0.62, color=np.where(clears, s.CORAL, s.MUTED2), zorder=2)
    a.set_yticks(y); a.set_yticklabels(m.club, fontsize=8.6, color=s.INK, family=s.SANS)
    for yy, v in zip(y, m.idx_all):
        a.text(v + (0.025 if v >= 0 else -0.025), yy, f"{v:+.2f}", va="center", ha="left" if v >= 0 else "right",
               fontsize=7.6, color=s.MUTED, family=s.SANS)
    a.set_ylim(-0.7, len(m) - 0.3)
    lim = max(abs(m.idx_all).max(), abs(q10)) + 0.18; a.set_xlim(-lim, lim)
    a.grid(False); a.grid(axis="x", color=s.HAIR, lw=0.5); a.set_axisbelow(True)
    top = len(m) - 0.1
    a.text(q50, top, "Top 5 median", ha="center", va="bottom", fontsize=7.6, color=s.INK, family=s.SANS)
    a.text(q25, top + 0.75, "middle 50% of Top 5 clubs", ha="left", va="bottom", fontsize=7.6, color=s.MUTED, family=s.SANS)
    a.text(q10, top, "Top 5 10th pct", ha="right", va="bottom", fontsize=7.6, color=s.MUTED, family=s.SANS)
    n = int(clears.sum())
    a.text(0.99, 0.03, f"{n} of {len(m)} MLS clubs clear\nthe Top 5 bottom-quartile bar", transform=a.transAxes, ha="right",
           va="bottom", fontsize=9.5, color=s.CORAL, family=s.SANS, path_effects=B(s.CORAL, 0.5))
    return fig


# ------------------------------------------------------------------ 4. benchmark table
def bench_table(s):
    W, H = 12.5, 9.3
    fig, ax, fx, fy = frame(s, W, H, "Benchmark  ·  what an MLS side needs",
                            "The Top 5 bar, metric by metric",
                            "Bar = the level of a bottom-quartile Top 5 club. Floor = the weakest of the five leagues on that metric.")
    cols = [("Metric", 0.5, "left"), ("MLS", 5.55, "right"), ("Top 5 avg", 6.75, "right"), ("Top 5 floor", 8.25, "right"),
            ("Top 5 bar", 9.45, "right"), ("MLS clubs\nclearing bar", 10.75, "right"), ("Gap p", 11.05, "left")]
    top = 1.85
    for c, x, ha in cols:
        ax.text(fx(x), 1 - fy(top), c.upper(), transform=ax.transAxes, ha=ha, va="bottom", fontsize=7.4,
                color=s.MUTED, family=s.SANS, path_effects=B(s.MUTED, 0.3), linespacing=1.15)
    ax.plot([fx(0.5), 1 - fx(0.32)], [1 - fy(top + 0.08)] * 2, color=s.INK, lw=1, transform=ax.transAxes)
    y = top + 0.32; rh = 0.52
    for grp in ["Intensity", "Commitment", "Awareness"]:
        y += 0.10
        ax.text(fx(0.5), 1 - fy(y + 0.12), grp.upper(), transform=ax.transAxes, fontsize=8.6, color=s.CORAL,
                family=s.SANS, path_effects=B(s.CORAL, 0.5), va="center")
        y += 0.30
        for k, lab, g, hib in [m for m in METRICS if m[2] == grp]:
            r = G[G.metric == k].iloc[0]; yc = 1 - fy(y + rh / 2)
            meets = (r.mls >= r.t5_club_p25) if hib else (r.mls <= r.t5_club_p25)
            above_avg = (r.mls >= r.t5) if hib else (r.mls <= r.t5)
            f = "{:.2f}" if abs(r.mls) < 3 else "{:.1f}"
            arrow = "  (higher)" if hib else "  (lower)"
            ax.text(fx(0.5), yc, lab, transform=ax.transAxes, va="center", fontsize=8.8, color=s.INK, family=s.SANS)
            ax.text(fx(0.5), yc - fy(0.0), "", transform=ax.transAxes)
            ax.text(fx(5.55), yc, f.format(r.mls), transform=ax.transAxes, ha="right", va="center", fontsize=10,
                    color=s.INK if above_avg else s.CORAL, family=s.SANS, path_effects=B(s.INK if above_avg else s.CORAL, 0.5))
            ax.text(fx(6.75), yc, f.format(r.t5), transform=ax.transAxes, ha="right", va="center", fontsize=9.2, color=s.INK, family=s.SANS)
            ax.text(fx(8.25), yc, f"{f.format(r.t5_floor)}", transform=ax.transAxes, ha="right", va="center", fontsize=9.2, color=s.INK, family=s.SANS)
            ax.text(fx(8.25), yc - fy(0.17), r.t5_floor_league, transform=ax.transAxes, ha="right", va="center", fontsize=6.6, color=s.MUTED, family=s.SANS)
            ax.text(fx(9.45), yc, f"{'≥' if hib else '≤'} {f.format(r.t5_club_p25)}", transform=ax.transAxes, ha="right", va="center",
                    fontsize=9.6, color=s.INK, family=s.SANS, path_effects=B(s.INK, 0.4))
            ax.text(fx(10.75), yc, f"{int(r.mls_clubs_clear_bar)} / {int(r.mls_clubs)}", transform=ax.transAxes, ha="right", va="center",
                    fontsize=9.2, color=s.INK, family=s.SANS)
            sig = r.p < 0.05
            ax.text(fx(11.1), yc, format_p(r.p), transform=ax.transAxes, ha="left", va="center", fontsize=7.6,
                    color=s.CANVAS if sig else s.MUTED, family=s.SANS,
                    bbox=dict(boxstyle="round,pad=0.38,rounding_size=0.8", fc=s.BRAND_CORAL if sig else "none",
                              ec=s.BRAND_CORAL if sig else s.MUTED, lw=0.9))
            y += rh
            ax.plot([fx(0.5), 1 - fx(0.32)], [1 - fy(y)] * 2, color=s.HAIR, lw=0.6, transform=ax.transAxes)
    ax.text(fx(0.5), 1 - fy(y + 0.32), "MLS value in coral = below the Top 5 average on that metric. Gap p: MLS vs Top 5 average, bootstrap over matches; filled = significant at 5%.",
            transform=ax.transAxes, fontsize=7.6, color=s.MUTED, family=s.SANS, va="center")
    return fig


if __name__ == "__main__":
    import sys
    only = sys.argv[1:]
    for name, fn in [("01_mls_vs_t5_gap", gap_chart), ("02_ppda_trend", ppda_trend),
                     ("03_mls_club_readiness", club_ready), ("04_benchmark_table", bench_table)]:
        if not only or name in only:
            print(render_all(fn, name, OUT, themes=(["Fog"] if "fog" in only else None)))
