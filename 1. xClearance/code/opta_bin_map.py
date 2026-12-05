"""Opta Box Relief, Pitch Bin Value Maps (24–25) in Navy Waltzing Analytics Style.

Maps tactical landing bins across the defensive half:
  24_pitch_bin_value_relief.png     Mean Execution Value Added (xRelief_post - xRelief_pre, in pp) + 10 s Relief % per bin
  25_pitch_bin_value_shot_risk.png  Observed 25 s Opponent Shot Risk (%) per landing bin

Run:  python opta_bin_map.py
Out:  Visuals/opta/24_pitch_bin_value_relief.png, 25_pitch_bin_value_shot_risk.png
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

from wa_style import (CANVAS, CORAL, HAIR, INK, MUTED, MUTED2, POS_COLOR, SANS,  # noqa: E402
                      draw_footer, draw_masthead, setup_figure)

OUT = Path(__file__).parent / "out" / "opta"
VIS = Path(__file__).parent / "visuals"
TEAL = POS_COLOR["DEF"]   # #1FA88C
STEEL = POS_COLOR["MID"]  # #5B8AC9
AMBER = "#F5A623"
PANEL = "#1B2A38"

SRC = "Data: Opta open-play events, NED & BEL 1st/2nd tiers 2024–2027 (18,054 qualifying clearances) | Model: WA Box Relief"
DATE = "Marc Lamberts | Created on 04-12-2026"

CMAP_VAL = LinearSegmentedColormap.from_list("bin_val", [CORAL, "#273847", TEAL])
CMAP_RISK = LinearSegmentedColormap.from_list("bin_risk", [TEAL, "#273847", CORAL])

# Tactical grid in vertical half-pitch plot coordinates:
#   px in [-34, 34] (5 lanes matching Wide R / HS R / Central / HS L / Wide L)
#   py in [0, 52.5] (own goal at py = 52.5, halfway at py = 0)
X_EDGES = [-34.0, -20.16, -9.16, 9.16, 20.16, 34.0]
Y_EDGES = [0.0, 10.5, 17.5, 26.0, 34.65, 52.5]


def save(fig, name):
    VIS.mkdir(parents=True, exist_ok=True)
    fig.savefig(VIS / name, dpi=200, facecolor=CANVAS)
    plt.close(fig)
    print("saved", name)


def draw_bin_map(df, value_col, label_fn, cmap, vmin, vmax, cb_label, out_name, eyebrow, title, sub):
    q = df[df["qualifies"]].dropna(subset=["land_x", "land_y", value_col]).copy()
    # Map to vertical half-pitch: px = -land_y, py = -land_x
    q["px"] = (-q["land_y"]).clip(-33.99, 33.99)
    q["py"] = (-q["land_x"]).clip(0.01, 52.49)
    q["bx"] = pd.cut(q["px"], bins=X_EDGES, labels=False)
    q["by"] = pd.cut(q["py"], bins=Y_EDGES, labels=False)
    g = q.groupby(["bx", "by"]).agg(
        val=(value_col, "mean"),
        rel=("relief_10s", "mean"),
        n=(value_col, "size"),
    )

    fig, ax, fx, fy = setup_figure(10.0, 8.2, dpi=200)
    draw_masthead(fig, ax, fx, fy, eyebrow, title, sub, title_fontsize=17)
    draw_footer(fig, ax, fx, fy, SRC, DATE)

    a = fig.add_axes([0.07, 0.10, 0.85, 0.72])
    a.set_xlim(-35.5, 35.5)
    a.set_ylim(-1.5, 55.0)
    a.set_aspect("equal")
    a.axis("off")
    a.set_facecolor(CANVAS)

    # Pitch outline
    c = MUTED2
    a.add_patch(Rectangle((-34, 0), 68, 52.5, facecolor=PANEL, edgecolor=c, lw=1.2, zorder=0))

    for ix in range(len(X_EDGES) - 1):
        for iy in range(len(Y_EDGES) - 1):
            x0, x1 = X_EDGES[ix], X_EDGES[ix + 1]
            y0, y1 = Y_EDGES[iy], Y_EDGES[iy + 1]
            # Skip the central penalty box (qualifying clearances never land inside it)
            if x0 >= -20.16 and x1 <= 20.16 and y0 >= 34.65:
                continue
            if (ix, iy) not in g.index or g.loc[(ix, iy), "n"] < 25:
                a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                                      facecolor=PANEL, edgecolor=HAIR, lw=0.6, alpha=0.5, zorder=1))
                continue
            row = g.loc[(ix, iy)]
            norm = float(np.clip((row["val"] - vmin) / (vmax - vmin), 0.0, 1.0))
            a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                                  facecolor=cmap(norm), edgecolor=INK, lw=0.8, alpha=0.88, zorder=1))
            txt = label_fn(row)
            a.text((x0 + x1) / 2, (y0 + y1) / 2, txt,
                   ha="center", va="center", fontsize=8.0, fontweight="bold", color=INK, zorder=5)

    # Crisp pitch markings on top
    a.add_patch(Rectangle((-20.16, 34.65), 40.32, 17.85, fill=False, ec=INK, lw=1.3, zorder=4))
    a.add_patch(Rectangle((-9.16, 46.41), 18.32, 6.09, fill=False, ec=INK, lw=1.1, zorder=4))
    a.add_patch(Rectangle((-3.66, 52.5), 7.32, 1.5, fill=False, ec=INK, lw=1.4, zorder=4))
    a.add_patch(Circle((0, 41.5), 0.35, color=INK, zorder=4))
    a.add_patch(Arc((0, 41.5), 18.3, 18.3, theta1=225, theta2=315, ec=INK, lw=1.1, zorder=4))
    a.plot([-34, 34], [17.5, 17.5], color=AMBER, lw=1.0, ls="--", zorder=4)

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin, vmax))
    cb = fig.colorbar(sm, ax=a, fraction=0.025, pad=0.02)
    cb.set_label(cb_label, color=MUTED2, fontsize=8.8)
    cb.ax.tick_params(colors=MUTED2, labelsize=8.2)
    save(fig, out_name)


def main():
    df = pd.read_parquet(OUT / "scored.parquet")
    df["exec_pp"] = df["execution"] * 100.0
    df["shot25_pct"] = df["shot_25s"] * 100.0

    draw_bin_map(
        df,
        value_col="exec_pp",
        label_fn=lambda r: f"{r['val']:+.1f} pp\n({r['rel']:.0%} rel)",
        cmap=CMAP_VAL,
        vmin=-14.0,
        vmax=14.0,
        cb_label="Execution Value Added (pp)",
        out_name="24_pitch_bin_value_relief.png",
        eyebrow="Opta Box Relief | 24 Pitch Bin Value Map",
        title="Which landing bins add or lose relief value?",
        sub="Mean Execution Value Added (Execution - Situation Relief, in pp) and 10 s relief % per pitch bin (min n=25).",
    )

    draw_bin_map(
        df,
        value_col="shot25_pct",
        label_fn=lambda r: f"{r['val']:.1f}%",
        cmap=CMAP_RISK,
        vmin=6.0,
        vmax=26.0,
        cb_label="25 s Opponent Shot Risk (%)",
        out_name="25_pitch_bin_value_shot_risk.png",
        eyebrow="Opta Box Relief | 25 Pitch Bin Shot Risk",
        title="Where on the pitch do clearances prevent shots for 25 seconds?",
        sub="Observed opponent shot probability within 25 s by clearance landing bin (dashed amber = own third).",
    )


if __name__ == "__main__":
    main()
