"""xClearance: average clearance vectors per starting zone, all leagues pooled.

Replaces the random-sample vector map (04) with an average: for every starting zone,
one arrow from the mean contact point to the mean landing point, split by outcome
(relief within 10 s vs failure). No club, player or league is singled out.

Run:  python pitch_averages.py
Out:  Visuals/opta/04_pitch_average_vectors.png
"""
import matplotlib
matplotlib.use("Agg")
import pandas as pd
from matplotlib.patches import Rectangle

from opta_charts import (CANVAS, CORAL, HAIR, INK, MUTED2, OUT, TEAL, P, frame, half_pitch, save,
                         zone_rects)

SRC_ALL = "Data: Opta, all four NED & BEL leagues pooled, 2024/25-2026/27 | Model: Waltzing Analytics xClearance"
# central zones share the same mean width, so their arrows are spread sideways (metres) for legibility
SPREAD = {1: -5.5, 2: 0.0, 3: 5.5}


def main():
    d = pd.read_parquet(OUT / "scored.parquet")
    q = d[d["qualifies"].astype(bool)].dropna(subset=["x", "y", "land_x", "land_y"])
    q = q[q["zone"].between(1, 7)]
    g = (q.groupby(["zone", "relief_10s"])
          .agg(n=("x", "size"), x=("x", "mean"), y=("y", "mean"),
               lx=("land_x", "mean"), ly=("land_y", "mean"), L=("length", "mean"))
          .reset_index())
    rate = q.groupby("zone")["relief_10s"].mean()

    fig, fx, fy = frame(
        9.6, 7.0,
        "xClearance | Average clearance vectors",
        "Clearances that bring relief travel four to six metres further",
        "Mean contact-to-landing vector per starting zone, 18,054 qualifying clearances. "
        "Central zones spread sideways for legibility.",
        src=SRC_ALL,
    )
    a = fig.add_axes([0.06, 0.12, 0.88, 0.66])
    a.set_facecolor(CANVAS)
    half_pitch(a, to_x=0.0)
    a.set_ylim(11.0, 55.0)

    for z, x0, x1, y0, y1, _ in zone_rects():
        px0, py0 = P(x0, y1)
        px1, py1 = P(x1, y0)
        a.add_patch(Rectangle((min(px0, px1), min(py0, py1)), abs(px1 - px0), abs(py1 - py0),
                              fill=False, ec=HAIR, lw=0.8, ls=":", zorder=3))

    off = {0: -1.3, 1: 1.3}
    for _, r in g.iterrows():
        col = TEAL if r["relief_10s"] == 1 else CORAL
        sx, sy = P(r["x"], r["y"])
        ex, ey = P(r["lx"], r["ly"])
        o = off[int(r["relief_10s"])] + SPREAD.get(int(r["zone"]), 0.0)
        a.annotate("", xy=(ex + o, ey), xytext=(sx + o, sy),
                   arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4, mutation_scale=14), zorder=6)
        tip = ex + o
        zn, ok = int(r["zone"]), int(r["relief_10s"])
        if zn in (4, 5):
            kw = dict(x=tip - 1.2, y=ey, ha="right", va="center")
        elif zn in (6, 7):
            kw = dict(x=tip + 1.2, y=ey, ha="left", va="center")
        elif zn == 1:
            kw = dict(x=tip - 1.0, y=ey, ha="right", va="center")
        elif zn == 2 or ok == 0:
            kw = dict(x=tip, y=ey - 1.0, ha="center", va="top")
        else:
            kw = dict(x=tip + 1.0, y=ey, ha="left", va="center")
        a.text(kw.pop("x"), kw.pop("y"), f"{r['L']:.0f} m", color=col, fontsize=8.2,
               fontweight="bold", zorder=7, **kw)

    for z, x0, x1, y0, y1, label in zone_rects():
        cx, cy = P((x0 + x1) / 2, (y0 + y1) / 2)
        cx += SPREAD.get(z, 0.0) * (1 if z != 2 else 0)
        a.text(cx, cy, f"{rate[z]:.0%}", color=INK, fontsize=8,
               ha="center", va="center", zorder=8,
               bbox=dict(boxstyle="round,pad=0.25", fc=CANVAS, ec="none", alpha=0.85))

    a.text(0, 12.5, "Label at each arrow = mean clearance length. % in each zone = relief rate from that zone.",
           color=MUTED2, fontsize=8.5, ha="center", zorder=8)
    a.plot([], [], color=TEAL, lw=2.4, label="Relief within 10 s")
    a.plot([], [], color=CORAL, lw=2.4, label="Failure within 10 s")
    a.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.09), ncol=2, fontsize=9.5,
             labelcolor=INK)
    save(fig, "04_pitch_average_vectors.png")


if __name__ == "__main__":
    main()
