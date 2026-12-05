"""Opta xClearance, Navy Waltzing Analytics Single-Visual PNG Suite (01–13).

Every visual has its own dedicated PNG (no multi-panel charts), zero overlapping labels,
and 5 pitch-based visuals in the dark-navy/coral Waltzing Analytics house style (`wa_style.py`).

Run:  python opta_charts.py
Out:  Visuals/opta/01_*.png .. 13_*.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Arc, Circle, Rectangle
from scipy.ndimage import gaussian_filter
from sklearn.metrics import roc_auc_score

from wa_style import (CANVAS, CORAL, HAIR, INK, MUTED, MUTED2, POS_COLOR, SANS, SERIF,  # noqa: E402
                      draw_footer, draw_masthead, setup_figure)

OUT = Path(__file__).parent / "out" / "opta"
VIS = Path(__file__).parent / "visuals"
TEAL = POS_COLOR["DEF"]   # #1FA88C
STEEL = POS_COLOR["MID"]  # #5B8AC9
AMBER = "#F5A623"
PANEL = "#1B2A38"

SRC = "Data: Opta open-play events, NED & BEL 1st/2nd tiers 2024–2027 (18,054 qualifying clearances) | Model: WA Box Relief"
DATE = "Marc Lamberts | Created on 04-12-2026"

CMAP_RELIEF = LinearSegmentedColormap.from_list("navy_relief", [CORAL, "#273847", TEAL])
CMAP_DANGER = LinearSegmentedColormap.from_list("navy_danger", [TEAL, "#273847", CORAL])
CMAP_SB = LinearSegmentedColormap.from_list("navy_sb", ["#1B2A38", STEEL, AMBER])


def save(fig, name):
    VIS.mkdir(parents=True, exist_ok=True)
    fig.savefig(VIS / name, dpi=200, facecolor=CANVAS)
    plt.close(fig)
    print("saved", name)


def frame(w, h, eyebrow, title, sub, src=SRC):
    fig, ax, fx, fy = setup_figure(w, h, dpi=200)
    draw_masthead(fig, ax, fx, fy, eyebrow, title, sub, title_fontsize=17)
    draw_footer(fig, ax, fx, fy, src, DATE)
    return fig, fx, fy


def plot_ax(fig, rect, polar=False):
    a = fig.add_axes(rect, polar=polar)
    a.set_facecolor(CANVAS)
    for s in a.spines.values():
        s.set_color(HAIR)
        s.set_linewidth(0.8)
    if not polar:
        a.spines["top"].set_visible(False)
        a.spines["right"].set_visible(False)
    a.tick_params(colors=MUTED2, labelsize=8.8, length=3)
    return a


def P(x, y):
    """Map centered 105x68m coords (own goal x=-52.5, left=+y) to vertical half-pitch."""
    return -np.asarray(y), -np.asarray(x)


def half_pitch(a, to_x=0.0):
    a.set_xlim(-35.5, 35.5)
    a.set_ylim(-to_x - 1.5, 55.0)
    a.set_aspect("equal")
    a.axis("off")
    c = MUTED2
    a.add_patch(Rectangle((-34, -to_x), 68, 52.5 + to_x, facecolor=PANEL, edgecolor=c, lw=1.2, zorder=0))
    for y_band in np.arange(-to_x, 52.5, 10.5):
        h_b = min(5.25, 52.5 - y_band)
        if h_b > 0:
            a.add_patch(Rectangle((-34, y_band), 68, h_b, facecolor="#1E2F3E", edgecolor="none", alpha=0.45, zorder=0))
    a.add_patch(Rectangle((-20.16, 34.65), 40.32, 17.85, fill=False, ec=c, lw=1.15, zorder=4))
    a.add_patch(Rectangle((-9.16, 46.41), 18.32, 6.09, fill=False, ec=c, lw=1.05, zorder=4))
    a.add_patch(Rectangle((-3.66, 52.5), 7.32, 1.5, fill=False, ec=c, lw=1.35, zorder=4))
    a.add_patch(Circle((0, 41.5), 0.35, color=c, zorder=4))
    a.add_patch(Arc((0, 41.5), 18.3, 18.3, theta1=225, theta2=315, ec=c, lw=1.05, zorder=4))
    a.plot([-34, 34], [17.5, 17.5], color=HAIR, lw=0.9, ls="--", zorder=3)


def zone_rects():
    return [
        (1, -52.5, -46.41, -9.16, 9.16, "Z1 Six-yard"),
        (2, -46.41, -41.5, -9.16, 9.16, "Z2 Spot"),
        (3, -41.5, -34.65, -9.16, 9.16, "Z3 Edge"),
        (4, -52.5, -43.5, 9.16, 20.16, "Z4 Near L"),
        (5, -43.5, -34.65, 9.16, 20.16, "Z5 Far L"),
        (6, -52.5, -43.5, -20.16, -9.16, "Z6 Near R"),
        (7, -43.5, -34.65, -20.16, -9.16, "Z7 Far R"),
    ]


def place_labels(ax, items, dx_min, dy_min, xlim, ylim):
    """Greedy non-overlapping label placement with thin leader lines when displaced."""
    placed = []
    # Sort by y descending so top labels claim space first
    for x, y, text, col in sorted(items, key=lambda it: -it[1]):
        tx, ty = x + dx_min * 0.15, y + dy_min * 0.15
        # Try candidate offsets around the point
        candidates = [(0, 0)]
        for r in range(1, 7):
            for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
                candidates.append((r * dx_min * 0.55 * np.cos(ang), r * dy_min * 0.55 * np.sin(ang)))
        best = None
        for ox, oy in candidates:
            cx, cy = tx + ox, ty + oy
            if cx < xlim[0] + dx_min * 0.2 or cx > xlim[1] - dx_min * 1.1:
                continue
            if cy < ylim[0] + dy_min * 0.2 or cy > ylim[1] - dy_min * 0.3:
                continue
            if all(abs(cx - px) >= dx_min or abs(cy - py) >= dy_min for px, py in placed):
                best = (cx, cy)
                break
        if best is None:
            continue
        cx, cy = best
        placed.append((cx, cy))
        if np.hypot((cx - x) / dx_min, (cy - y) / dy_min) > 0.6:
            ax.plot([x, cx], [y, cy], color=MUTED, lw=0.6, alpha=0.65, zorder=3)
        ax.text(cx, cy, text, fontsize=7.6, color=col, fontweight="bold", va="center", zorder=5)


# ------------------------------------------------------------------ 01-05 Pitch Visuals
def chart_01_pitch_zone_relief(df):
    q = df[df["qualifies"]]
    z = q.groupby("zone").agg(n=("relief_10s", "size"), rel=("relief_10s", "mean"))
    fig, fx, fy = frame(
        9.6, 7.6,
        "Opta Box Relief | 01 Box Zone Relief",
        "Clearances from the six-yard box fail nearly a third of the time",
        "10-second relief rate (%) by starting box zone (qualifying clearances landing outside box & >= 18 m from goal).",
    )
    a = fig.add_axes([0.08, 0.10, 0.84, 0.72])
    a.set_facecolor(CANVAS)
    half_pitch(a, to_x=-26.0)
    a.set_ylim(25.5, 55.0)
    for zid, x0, x1, y0, y1, lbl in zone_rects():
        if zid not in z.index:
            continue
        val, n = z.loc[zid, "rel"], int(z.loc[zid, "n"])
        norm = float(np.clip((val - 0.68) / (0.82 - 0.68), 0, 1))
        px0, py0 = P(x1, y1)
        px1, py1 = P(x0, y0)
        a.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0,
                              facecolor=CMAP_RELIEF(norm), edgecolor=INK, lw=1.1, alpha=0.92, zorder=2))
        a.text((px0 + px1) / 2, (py0 + py1) / 2, f"{lbl}\n{val:.1%}  (n={n:,})",
               ha="center", va="center", fontsize=9.0, fontweight="bold", color=INK, zorder=4)
    save(fig, "01_pitch_zone_relief.png")


def chart_02_pitch_zone_markov(df):
    q = df[df["qualifies"]]
    z = q.groupby("zone").agg(n=("markov_shot", "size"), shot=("markov_shot", "mean"))
    fig, fx, fy = frame(
        9.6, 7.6,
        "Opta Box Relief | 02 Box Zone Shot Danger",
        "Central six-yard and penalty-spot clearances carry the highest shot risk",
        "Markov P(opponent shot before relief) by starting box zone across 34,678 qualifying clearances.",
    )
    a = fig.add_axes([0.08, 0.10, 0.84, 0.72])
    a.set_facecolor(CANVAS)
    half_pitch(a, to_x=-26.0)
    a.set_ylim(25.5, 55.0)
    for zid, x0, x1, y0, y1, lbl in zone_rects():
        if zid not in z.index:
            continue
        val, n = z.loc[zid, "shot"], int(z.loc[zid, "n"])
        norm = float(np.clip((val - 0.08) / (0.18 - 0.08), 0, 1))
        px0, py0 = P(x1, y1)
        px1, py1 = P(x0, y0)
        a.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0,
                              facecolor=CMAP_DANGER(norm), edgecolor=INK, lw=1.1, alpha=0.92, zorder=2))
        a.text((px0 + px1) / 2, (py0 + py1) / 2, f"{lbl}\n{val:.1%}  (n={n:,})",
               ha="center", va="center", fontsize=9.0, fontweight="bold", color=INK, zorder=4)
    save(fig, "02_pitch_zone_markov_shot.png")


def chart_03_pitch_landing_density(df):
    q = df[df["qualifies"]].dropna(subset=["land_x", "land_y"])
    fig, fx, fy = frame(
        9.6, 8.2,
        "Opta Box Relief | 03 Landing Density",
        "Where qualifying box clearances land across the defensive half",
        "Gaussian-smoothed landing density (outside penalty area & >= 18 m from goal) with contour lines.",
    )
    a = fig.add_axes([0.08, 0.10, 0.84, 0.72])
    a.set_facecolor(CANVAS)
    half_pitch(a, to_x=0.0)
    px, py = P(q["land_x"].values, q["land_y"].values)
    H, xedges, yedges = np.histogram2d(px, py, bins=[136, 105], range=[[-34, 34], [0, 52.5]])
    Z = gaussian_filter(H.T, sigma=3.5)
    Z_masked = np.ma.masked_where(Z < np.percentile(Z[Z > 0], 15), Z)
    cmap_kde = LinearSegmentedColormap.from_list("kde", [PANEL, STEEL, AMBER, CORAL])
    im = a.imshow(Z_masked, extent=[-34, 34, 0, 52.5], origin="lower", cmap=cmap_kde,
                  interpolation="bilinear", aspect="auto", alpha=0.88, zorder=1)
    a.contour(np.linspace(-34, 34, 136), np.linspace(0, 52.5, 105), Z, levels=6,
              colors=INK, linewidths=0.55, alpha=0.35, zorder=2)
    a.add_patch(Arc((0, 52.5), 36.0, 36.0, theta1=180, theta2=360, ec=AMBER, lw=1.6, ls="--", zorder=5))
    a.text(0, 32.8, "18 m minimum radius", ha="center", fontsize=8.8, color=AMBER, fontweight="bold", zorder=6)
    a.text(-32.5, 18.5, "Own third (-17.5 m)", ha="left", fontsize=8.2, color=MUTED2, zorder=6)
    cb = fig.colorbar(im, ax=a, fraction=0.025, pad=0.02)
    cb.set_label("Relative landing density", color=MUTED2, fontsize=8.5)
    cb.ax.tick_params(colors=MUTED2, labelsize=8)
    save(fig, "03_pitch_landing_density.png")


def chart_04_pitch_vectors(df):
    q = df[df["qualifies"]].dropna(subset=["x", "y", "land_x", "land_y"]).copy()
    rel = q[q["relief_10s"] == 1].sample(n=min(120, (q["relief_10s"] == 1).sum()), random_state=7)
    fail = q[q["relief_10s"] == 0].sample(n=min(120, (q["relief_10s"] == 0).sum()), random_state=7)

    fig, fx, fy = frame(
        9.6, 8.2,
        "Opta Box Relief | 04 Clearance Vectors",
        "Relieved clears reach the flanks; failed clears stay central",
        "120 relieved (teal) vs. 120 failed <= 10 s (coral) vectors with 75%-mass landing contours.",
    )
    a = fig.add_axes([0.08, 0.10, 0.84, 0.72])
    a.set_facecolor(CANVAS)
    half_pitch(a, to_x=0.0)

    # Smooth landing contours for full dataset
    for full_sub, col in [(q[q["relief_10s"] == 0], CORAL), (q[q["relief_10s"] == 1], TEAL)]:
        fxp, fyp = P(full_sub["land_x"].values, full_sub["land_y"].values)
        H, _, _ = np.histogram2d(fxp, fyp, bins=[100, 80], range=[[-34, 34], [0, 52.5]])
        Z = gaussian_filter(H.T, sigma=3.5)
        a.contour(np.linspace(-34, 34, 100), np.linspace(0, 52.5, 80), Z,
                  levels=[np.percentile(Z[Z > 0], 72), np.percentile(Z[Z > 0], 88)],
                  colors=[col], linewidths=1.3, alpha=0.7, zorder=2)

    for sub, col, lbl, z in [(fail, CORAL, "Failed <= 10 s", 3), (rel, TEAL, "Relieved 10 s", 4)]:
        sx, sy = P(sub["x"].values, sub["y"].values)
        ex, ey = P(sub["land_x"].values, sub["land_y"].values)
        for i in range(len(sub)):
            a.annotate("", xy=(ex[i], ey[i]), xytext=(sx[i], sy[i]),
                       arrowprops=dict(arrowstyle="-|>", color=col, lw=0.85, alpha=0.45, mutation_scale=7,
                                       connectionstyle="arc3,rad=0.08"), zorder=z)
        a.scatter(ex, ey, s=14, color=col, alpha=0.88, edgecolors=CANVAS, lw=0.4, zorder=z + 1, label=lbl)
    a.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.05), ncol=2, fontsize=9.5, labelcolor=INK)
    save(fig, "04_pitch_clearance_vectors.png")


def chart_05_pitch_second_ball(df):
    q = df[df["qualifies"]].dropna(subset=["land_x", "land_y", "second_ball_won"]).copy()
    fig, fx, fy = frame(
        9.6, 8.2,
        "Opta Box Relief | 05 Second-Ball Recovery Map",
        "Where does the defending team win the second ball?",
        "Gaussian-smoothed second-ball win rate (%) by clearance landing location (with 30% & 40% contours).",
    )
    a = fig.add_axes([0.08, 0.10, 0.84, 0.72])
    a.set_facecolor(CANVAS)
    half_pitch(a, to_x=0.0)
    px, py = P(q["land_x"].values, q["land_y"].values)
    w = q["second_ball_won"].values * 100.0
    cnt, _, _ = np.histogram2d(px, py, bins=[136, 105], range=[[-34, 34], [0, 52.5]])
    tot, _, _ = np.histogram2d(px, py, bins=[136, 105], range=[[-34, 34], [0, 52.5]], weights=w)
    s_cnt = gaussian_filter(cnt.T, sigma=4.5)
    s_tot = gaussian_filter(tot.T, sigma=4.5)
    rate = np.divide(s_tot, np.where(s_cnt < 0.2, np.nan, s_cnt))
    norm_rate = np.clip((np.nan_to_num(rate, nan=30.0) - 18.0) / (52.0 - 18.0), 0, 1)
    rgba = CMAP_SB(norm_rate)
    # Smooth alpha fade where sample support is low (no jagged mask edges)
    rgba[..., 3] = np.clip((s_cnt - 0.3) / 2.2, 0.0, 0.92)
    a.imshow(rgba, extent=[-34, 34, 0, 52.5], origin="lower", interpolation="bilinear", aspect="auto", zorder=1)
    a.contour(np.linspace(-34, 34, 136), np.linspace(0, 52.5, 105),
              np.where(s_cnt >= 1.2, rate, np.nan), levels=[25, 35, 45],
              colors=INK, linewidths=0.75, alpha=0.45, zorder=2)
    sm = plt.cm.ScalarMappable(cmap=CMAP_SB, norm=plt.Normalize(18, 52))
    cb = fig.colorbar(sm, ax=a, fraction=0.025, pad=0.02)
    cb.set_label("2nd Ball Won (%)", color=MUTED2, fontsize=8.5)
    cb.ax.tick_params(colors=MUTED2, labelsize=8)
    save(fig, "05_pitch_second_ball_map.png")


# ------------------------------------------------------------------ 06-13 Analytical Charts
def chart_06_lanes(df):
    q = df[df["qualifies"]]
    lanes = ["Wide L", "HS L", "Central", "HS R", "Wide R"][::-1]
    g = q.groupby("lane").agg(
        rel=("relief_10s", "mean"), sb=("second_ball_won", "mean"), shot=("shot_25s", "mean"), n=("relief_10s", "size")
    ).reindex(lanes)

    fig, fx, fy = frame(
        10.5, 6.8,
        "Opta Box Relief | 06 Landing Lane Trade-Off",
        "Wide clearances suppress shots; central clearances win more second balls",
        "10-second relief %, defending 2nd-ball win %, and 25-second opponent shot % by landing lane.",
    )
    a = plot_ax(fig, [0.14, 0.14, 0.80, 0.62])
    y = np.arange(len(lanes))
    h = 0.25
    a.barh(y + h, g["rel"] * 100, h, color=TEAL, label="10 s Relief %")
    a.barh(y, g["sb"] * 100, h, color=STEEL, label="2nd Ball Won %")
    a.barh(y - h, g["shot"] * 100, h, color=CORAL, label="Opponent Shot (25 s) %")
    for i, r in enumerate(g.itertuples()):
        a.text(r.rel * 100 + 1.0, i + h, f"{r.rel:.1%}", va="center", fontsize=8.5, color=TEAL, fontweight="bold")
        a.text(r.sb * 100 + 1.0, i, f"{r.sb:.1%}", va="center", fontsize=8.5, color=STEEL, fontweight="bold")
        a.text(r.shot * 100 + 1.0, i - h, f"{r.shot:.1%}", va="center", fontsize=8.5, color=CORAL, fontweight="bold")
    a.set_yticks(y)
    a.set_yticklabels([f"{l} (n={int(g.loc[l, 'n']):,})" for l in lanes], color=INK, fontweight="bold")
    a.set_xlim(0, 92)
    a.set_xlabel("Percentage (%)", color=MUTED2)
    a.grid(axis="x", color=HAIR, lw=0.7)
    a.set_axisbelow(True)
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.11), ncol=3, fontsize=9.2, labelcolor=INK)
    save(fig, "06_lane_outcomes.png")


def chart_07_fail_types(df):
    q = df[df["qualifies"]]
    fails = q[q["fail_10s"] != "none"]
    ct = pd.crosstab(fails["zone"], fails["fail_10s"], normalize="index").reindex(range(1, 8)).fillna(0) * 100
    fig, fx, fy = frame(
        10.2, 6.8,
        "Opta Box Relief | 07 Failure Modes by Zone",
        "How do failed clearances break down within 10 seconds?",
        "Share of 10-second failures by starting box zone (Z1 six-yard to Z7 far right).",
    )
    a = plot_ax(fig, [0.10, 0.15, 0.84, 0.61])
    cols = [("shot", CORAL, "Opponent Shot"), ("box_entry", AMBER, "Ball Back in Box"),
            ("throw_in", STEEL, "Own-Third Throw-in"), ("corner", "#8B7EC8", "Corner Against")]
    bot = np.zeros(len(ct))
    x = np.arange(len(ct))
    for k, c, lbl in cols:
        vals = ct[k].values if k in ct.columns else np.zeros(len(ct))
        a.bar(x, vals, 0.60, bottom=bot, color=c, label=lbl)
        for xi, v, b in zip(x, vals, bot):
            if v >= 9:
                a.text(xi, b + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=8.2, color=CANVAS, fontweight="bold")
        bot += vals
    a.set_xticks(x)
    a.set_xticklabels([f"Zone {i}" for i in range(1, 8)], color=INK, fontweight="bold")
    a.set_ylabel("Share of 10 s Failures (%)", color=MUTED2)
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.11), ncol=4, fontsize=8.8, labelcolor=INK)
    a.grid(axis="y", color=HAIR, lw=0.7)
    a.set_axisbelow(True)
    save(fig, "07_fail_types_by_zone.png")


def chart_08_length_curve(df):
    q = df[df["qualifies"]].dropna(subset=["length"]).copy()
    q = q[(q["length"] >= 12) & (q["length"] <= 58)]
    fig, fx, fy = frame(
        10.8, 7.0,
        "Opta Box Relief | 08 Clearance Length Curve",
        "10-second relief climbs steeply up to 35–45 m before plateauing",
        "Gaussian-smoothed outcomes (95% CI bands) by clearance length, with volume distribution along the base.",
    )
    a = plot_ax(fig, [0.09, 0.24, 0.83, 0.49])
    grid = np.linspace(14, 54, 81)
    L = q["length"].values
    bw = 2.2  # Gaussian kernel bandwidth (m)

    # Optimal zone highlight (35-45m)
    a.axvspan(35, 45, color=TEAL, alpha=0.10, zorder=0)
    a.text(40, 92, "OPTIMAL RELIEF ZONE (35–45 m)", ha="center", fontsize=8.0, fontweight="bold", color=TEAL)

    series = [
        ("relief_10s", TEAL, "10 s Relief %", 0.0),
        ("second_ball_won", STEEL, "2nd Ball Won %", 2.2),
        ("shot_25s", CORAL, "Opp Shot (25 s) %", -2.2),
    ]
    for col, c, lbl, y_off in series:
        sub = q.dropna(subset=[col])
        Ls = sub["length"].values
        ys = sub[col].values * 100.0
        mu = np.empty_like(grid)
        se = np.empty_like(grid)
        for idx_g, g in enumerate(grid):
            w = np.exp(-0.5 * ((Ls - g) / bw) ** 2)
            w_sum = w.sum()
            m = np.sum(w * ys) / w_sum
            n_eff = (w_sum ** 2) / np.sum(w ** 2)
            p = np.clip(m / 100.0, 1e-4, 1 - 1e-4)
            mu[idx_g] = m
            se[idx_g] = 1.96 * 100.0 * np.sqrt(p * (1 - p) / max(n_eff, 1.0))
        a.fill_between(grid, mu - se, mu + se, color=c, alpha=0.18, zorder=2)
        a.plot(grid, mu, lw=2.6, color=c, label=lbl, zorder=3)
        a.text(grid[-1] + 0.6, mu[-1] + y_off, f"{lbl.split(' %')[0]} ({mu[-1]:.0f}%)",
               va="center", fontsize=8.2, fontweight="bold", color=c)

    a.set_xlim(14, 62)
    a.set_ylim(0, 98)
    a.set_ylabel("Outcome Rate (%)", color=MUTED2)
    a.set_xticklabels([])
    a.grid(color=HAIR, lw=0.6)
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, 1.12), ncol=3, fontsize=9.0, labelcolor=INK)

    # Bottom volume strip
    a_hist = plot_ax(fig, [0.09, 0.135, 0.83, 0.08])
    counts, edges = np.histogram(L, bins=np.arange(14, 56, 1))
    a_hist.bar(edges[:-1] + 0.5, counts, width=0.85, color=MUTED, alpha=0.55)
    a_hist.set_xlim(14, 62)
    a_hist.set_yticks([])
    a_hist.spines["left"].set_visible(False)
    a_hist.set_xlabel("Clearance Length (m)", color=MUTED2)
    a_hist.text(14.5, counts.max() * 0.72, "Volume", fontsize=7.5, color=MUTED2)
    save(fig, "08_length_curve.png")


def chart_09_angle_rose(df):
    q = df[df["qualifies"]].dropna(subset=["angle"]).copy()
    fig, fx, fy = frame(
        9.4, 7.6,
        "Opta Box Relief | 09 Direction Rose",
        "Angled wide clearances achieve the highest 10-second relief",
        "Polar distribution of clearance angles (0° = straight upfield; ±90° = touchlines), coloured by 10 s relief rate.",
    )
    a = fig.add_axes([0.14, 0.12, 0.72, 0.68], polar=True)
    a.set_facecolor(PANEL)
    a.set_theta_zero_location("N")
    a.set_theta_direction(-1)
    bins = np.linspace(-np.pi, np.pi, 25)
    ang_rad = np.radians(q["angle"].values)
    counts, _ = np.histogram(ang_rad, bins=bins)
    rel_sum, _ = np.histogram(ang_rad, bins=bins, weights=q["relief_10s"].values)
    rates = np.divide(rel_sum, np.where(counts == 0, 1, counts))
    centers = (bins[:-1] + bins[1:]) / 2
    width = (2 * np.pi) / 24 * 0.9
    cols = [CMAP_RELIEF(np.clip((r - 0.65) / 0.22, 0, 1)) for r in rates]
    a.bar(centers, counts, width=width, color=cols, edgecolor=CANVAS, lw=0.7, alpha=0.93)
    a.tick_params(colors=MUTED2, labelsize=9)
    a.grid(color=HAIR, lw=0.7)
    sm = plt.cm.ScalarMappable(cmap=CMAP_RELIEF, norm=plt.Normalize(65, 87))
    cb = fig.colorbar(sm, ax=a, fraction=0.03, pad=0.08)
    cb.set_label("10 s Relief (%)", color=MUTED2, fontsize=8.8)
    cb.ax.tick_params(colors=MUTED2, labelsize=8)
    save(fig, "09_angle_rose.png")


def chart_10_player_quadrant(ps):
    sub = ps[ps["clearances"] >= 40].copy()
    fig, fx, fy = frame(
        11.6, 7.6,
        "Opta Box Relief | 10 Player Scouting Quadrant",
        "Separating pure relief specialists from second-ball generators",
        "X: 10 s relief over expected / 100 (EB-shrunk). Y: 2nd-ball wins over expected / 100 (EB-shrunk). Min 40 clearances.",
    )
    a = plot_ax(fig, [0.09, 0.13, 0.85, 0.63])
    a.axvline(0, color=MUTED, lw=1.0, ls="--")
    a.axhline(0, color=MUTED, lw=1.0, ls="--")

    comp_col = {"Eredivisie": AMBER, "Belgium First Division A": STEEL,
                "Eerste Divisie": TEAL, "Belgium Challenger Pro": "#8B7EC8"}
    for comp, c in comp_col.items():
        g = sub[sub["competition"] == comp]
        a.scatter(g["relief_oe_shrunk100"], g["second_ball_oe_shrunk100"],
                  s=g["clearances"] * 1.4, color=c, alpha=0.76, edgecolors=CANVAS, lw=0.6, label=comp)

    xlim, ylim = (-3.4, 3.6), (-4.3, 5.1)
    a.set_xlim(*xlim)
    a.set_ylim(*ylim)
    a.text(0.98, 0.97, "COMPLETE CLEARERS", transform=a.transAxes, ha="right", va="top", fontsize=8.2, fontweight="bold", color=TEAL)
    a.text(0.02, 0.97, "2ND-BALL SPECIALISTS", transform=a.transAxes, ha="left", va="top", fontsize=8.2, fontweight="bold", color=STEEL)
    a.text(0.98, 0.03, "PURE RELIEF", transform=a.transAxes, ha="right", va="bottom", fontsize=8.2, fontweight="bold", color=AMBER)

    top_lbl = pd.concat([
        sub.nlargest(7, "xclearance_score"),
        sub.nlargest(4, "relief_oe_shrunk100"),
        sub.nlargest(4, "second_ball_oe_shrunk100"),
    ]).drop_duplicates(subset=["competition", "player_id"])
    items = [(r.relief_oe_shrunk100, r.second_ball_oe_shrunk100, r.player_name, INK) for r in top_lbl.itertuples()]
    place_labels(a, items, dx_min=0.75, dy_min=0.40, xlim=xlim, ylim=ylim)

    a.set_xlabel("Relief Over Expected / 100 Clearances (EB-Shrunk)", color=MUTED2)
    a.set_ylabel("2nd Ball Over Expected / 100 Clearances (EB-Shrunk)", color=MUTED2)
    a.grid(color=HAIR, lw=0.6)
    a.set_axisbelow(True)
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.09), ncol=4, fontsize=8.8, labelcolor=INK)
    save(fig, "10_player_quadrant.png")


def chart_11_team_repressure(opp):
    sub = opp[(opp["competition"].isin(["Eredivisie", "Belgium First Division A"])) & (opp["against_clearances"] >= 80)].copy()
    sub = sub.sort_values("against_clearances", ascending=False).drop_duplicates(subset=["competition", "opp_team"])
    sub["own_relief_oe"] = -sub["pressure_B"]
    fig, fx, fy = frame(
        11.6, 7.6,
        "Opta Box Relief | 11 Team Clearances vs Re-Pressure Matrix",
        "Which clubs both clear their own box and sustain pressure on opponent clearances?",
        "X: Own defending relief OE/100 (-Pressure B). Y: Opponent fails forced OE/100 (Pressure A). Min 80 clearances.",
    )
    a = plot_ax(fig, [0.09, 0.13, 0.85, 0.63])
    a.axvline(0, color=MUTED, lw=1.0, ls="--")
    a.axhline(0, color=MUTED, lw=1.0, ls="--")

    for comp, c in [("Eredivisie", AMBER), ("Belgium First Division A", STEEL)]:
        g = sub[sub["competition"] == comp]
        a.scatter(g["own_relief_oe"], g["pressure_A"], s=95, color=c, edgecolors=CANVAS, lw=0.8, alpha=0.88, label=comp)

    xlim = (sub["own_relief_oe"].min() - 1.2, sub["own_relief_oe"].max() + 2.2)
    ylim = (sub["pressure_A"].min() - 1.0, sub["pressure_A"].max() + 1.2)
    a.set_xlim(*xlim)
    a.set_ylim(*ylim)
    items = [(r.own_relief_oe, r.pressure_A, r.opp_team, INK) for r in sub.itertuples()]
    place_labels(a, items, dx_min=1.9, dy_min=0.72, xlim=xlim, ylim=ylim)

    a.set_xlabel("Own Box Clearing Skill (Relief OE / 100, higher = better)", color=MUTED2)
    a.set_ylabel("Attacking Re-Pressure (Fails Forced OE / 100, higher = stronger)", color=MUTED2)
    a.grid(color=HAIR, lw=0.6)
    a.set_axisbelow(True)
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.09), ncol=2, fontsize=9.2, labelcolor=INK)
    save(fig, "11_team_repressure_matrix.png")


def chart_12_markov_threat():
    ab = pd.read_csv(OUT / "markov_absorption.csv", index_col=0).drop(index=["SHOT", "RELIEF"], errors="ignore")
    ab = ab.sort_values("p_shot", ascending=True)
    fig, fx, fy = frame(
        10.2, 6.8,
        "Opta Box Relief | 12 Markov Shot Threat",
        "Opponent box recoveries lead to a shot 34% of the time before relief",
        "12-state absorbing Markov chain: P(opponent shot before ball reaches middle third or 25 s elapse).",
    )
    a = plot_ax(fig, [0.16, 0.14, 0.78, 0.64])
    cols = [CORAL if s.startswith("O-") or s in ("CORNER_AG", "SP_AG") else TEAL for s in ab.index]
    a.barh(ab.index, ab["p_shot"] * 100, color=cols, height=0.65)
    for i, v in enumerate(ab["p_shot"]):
        a.text(v * 100 + 0.6, i, f"{v:.1%}", va="center", fontsize=8.8, color=INK, fontweight="bold")
    a.set_xlim(0, 40)
    a.set_xlabel("Markov P(Opponent Shot before Relief) %", color=MUTED2)
    a.grid(axis="x", color=HAIR, lw=0.6)
    a.set_axisbelow(True)
    save(fig, "12_markov_threat.png")


def chart_13_calibration(df):
    q = df[df["qualifies"]]
    fig, fx, fy = frame(
        10.0, 6.8,
        "Opta Box Relief | 13 Model Calibration",
        "Out-of-fold probability calibration across deciles",
        "5-fold match-grouped LightGBM predictions vs. observed 10 s relief and 2nd-ball win rates.",
    )
    a = plot_ax(fig, [0.11, 0.15, 0.82, 0.62])
    for col, tgt, c in [
        ("xRelief_pre", "relief_10s", STEEL),
        ("xRelief_post", "relief_10s", TEAL),
        ("xPass_clear", "second_ball_won", AMBER),
    ]:
        sub = q[[col, tgt]].dropna().copy()
        lbl = f"{col} (AUC {roc_auc_score(sub[tgt], sub[col]):.2f})"
        sub["bin"] = pd.qcut(sub[col], 10, duplicates="drop")
        g = sub.groupby("bin", observed=True).mean()
        a.plot(g[col], g[tgt], "o-", lw=2.4, ms=6.5, color=c, label=lbl)
    a.plot([0, 1], [0, 1], "--", color=MUTED, lw=1.1, label="Perfect calibration")
    a.set_xlabel("Predicted Probability", color=MUTED2)
    a.set_ylabel("Observed Rate", color=MUTED2)
    a.grid(color=HAIR, lw=0.6)
    a.legend(frameon=False, loc="upper left", fontsize=9.2, labelcolor=INK)
    save(fig, "13_model_calibration.png")


def main():
    df = pd.read_parquet(OUT / "scored.parquet")
    ps = pd.read_csv(OUT / "players_shrunk.csv")
    opp = pd.read_csv(OUT / "opposition.csv")

    chart_01_pitch_zone_relief(df)
    chart_02_pitch_zone_markov(df)
    chart_03_pitch_landing_density(df)
    chart_04_pitch_vectors(df)
    chart_05_pitch_second_ball(df)
    chart_06_lanes(df)
    chart_07_fail_types(df)
    chart_08_length_curve(df)
    chart_09_angle_rose(df)
    chart_10_player_quadrant(ps)
    chart_11_team_repressure(opp)
    chart_12_markov_threat()
    chart_13_calibration(df)


if __name__ == "__main__":
    main()
