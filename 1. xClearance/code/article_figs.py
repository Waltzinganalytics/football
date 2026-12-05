"""Figures for the xClearance long-form article (Article/xClearance_article.md).

Navy WA single-chart style, one PNG per figure, every number computed from out/opta.

Run:  python article_figs.py
Out:  Article/img/fig1_model_flow.png .. fig4_reliability.png
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from opta_charts import CANVAS, CORAL, HAIR, INK, MUTED, MUTED2, STEEL, TEAL, frame, plot_ax

ROOT = Path(__file__).parent
OUT = ROOT / "out" / "opta"
IMG = ROOT / "visuals" / "article"
SRC = "Data: Opta, NED & BEL tiers 1-2, 2024/25-2026/27 | Model: Waltzing Analytics xClearance"
GREY = "#6E7A86"


def save(fig, name):
    for a in fig.axes:
        a.set_axisbelow(True)
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / name, dpi=200, facecolor=CANVAS)
    plt.close(fig)
    print("saved", name)


def fig1_model_flow():
    src = ROOT / "Visuals" / "opta" / "19_model_architecture_flow.png"
    IMG.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, IMG / "fig1_model_flow.png")
    print("copied fig1_model_flow.png")


def fig2_length(q):
    bins = [0, 15, 20, 25, 30, 35, 40, 50, 200]
    labels = ["0-15", "15-20", "20-25", "25-30", "30-35", "35-40", "40-50", "50+"]
    q = q.assign(band=pd.cut(q["length"], bins, labels=labels))
    g = q.groupby("band", observed=True).agg(relief=("relief_10s", "mean"), shot=("shot_25s", "mean"),
                                              n=("relief_10s", "size")) * [100, 100, 1]
    fig, fx, fy = frame(10.0, 6.4, "xClearance | Clearance length",
                        "Relief and opponent shot rate by clearance length",
                        f"Share of {len(q):,} qualifying open-play box clearances, by length band (metres).", src=SRC)
    a = plot_ax(fig, [0.09, 0.16, 0.86, 0.60])
    x = np.arange(len(g))
    a.plot(x, g["relief"], "-o", color=TEAL, lw=2.6, ms=6.5, label="Relief within 10 s")
    a.plot(x, g["shot"], "-o", color=CORAL, lw=2.6, ms=6.5, label="Opponent shot within 25 s")
    for col, c in [("relief", TEAL), ("shot", CORAL)]:
        for i in (0, len(g) - 1):
            a.annotate(f"{g[col].iloc[i]:.1f}%", (x[i], g[col].iloc[i]), xytext=(0, 9), textcoords="offset points",
                       ha="center", color=INK, fontsize=9.5, fontweight="bold")
    a.set_xticks(x, labels)
    a.set_ylim(0, 105)
    a.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    a.set_xlabel("Clearance length (m)", color=MUTED2)
    a.grid(axis="y", color=HAIR, lw=0.6)
    a.legend(frameon=False, loc="center right", fontsize=9.5, labelcolor=INK)
    save(fig, "fig2_length_relief_shot.png")
    return g


def fig3_markov():
    ab = pd.read_csv(OUT / "markov_absorption.csv", index_col=0)["p_shot"] * 100
    zones = [("BOX", "In our box"), ("D3-C", "Defensive third, central"),
             ("D3-H", "Defensive third, half-space"), ("D3-W", "Defensive third, wide")]
    fig, fx, fy = frame(10.0, 6.6, "xClearance | After the clearance",
                        "Shot probability by the state play moves into",
                        "Probability that play ends in an opponent shot within 25 s, 12-state absorbing Markov chain.", src=SRC)
    a = plot_ax(fig, [0.30, 0.14, 0.62, 0.62])
    ys, labels = [], []
    y = 0.0
    for key, lab in zones:
        o, d = ab[f"O-{key}"], ab[f"D-{key}"]
        a.barh(y, o, height=0.36, color=CORAL)
        a.barh(y - 0.4, d, height=0.36, color=TEAL)
        a.text(o + 0.5, y, f"{o:.1f}%", va="center", color=INK, fontsize=9.3, fontweight="bold")
        a.text(d + 0.5, y - 0.4, f"{d:.1f}%", va="center", color=MUTED2, fontsize=9.3)
        ys.append(y - 0.2); labels.append(lab)
        y -= 1.2
    for key, lab in [("SP_AG", "Set piece against, our third"), ("CORNER_AG", "Corner against")]:
        a.barh(y - 0.2, ab[key], height=0.36, color=GREY)
        a.text(ab[key] + 0.5, y - 0.2, f"{ab[key]:.1f}%", va="center", color=MUTED2, fontsize=9.3)
        ys.append(y - 0.2); labels.append(lab)
        y -= 0.8
    a.set_yticks(ys, labels, color=INK, fontsize=9.5)
    a.set_xlim(0, 36)
    a.set_xticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
    a.grid(axis="x", color=HAIR, lw=0.6)
    a.tick_params(axis="y", length=0)
    from matplotlib.patches import Patch
    a.legend(handles=[Patch(color=CORAL, label="Opponent has the ball"), Patch(color=TEAL, label="Defending team has the ball"),
                      Patch(color=GREY, label="Restart against")], frameon=False, loc="lower right", fontsize=9, labelcolor=INK)
    save(fig, "fig3_markov_shot_by_state.png")
    return ab


def split_half(q, key, col, min_each):
    q = q.copy()
    q["k"] = q.groupby(key)["match_id"].transform(lambda s: s.rank(method="dense"))
    q["half"] = (q["k"] % 2).astype(int)
    g = q.groupby([key, "half"])[col].agg(["mean", "size"]).unstack()
    ok = (g["size"][0] >= min_each) & (g["size"][1] >= min_each)
    r = g["mean"][0][ok].corr(g["mean"][1][ok])
    return r, 2 * r / (1 + r), int(ok.sum())


def fig4_reliability(q):
    metrics = [("length", "Average clearance length"), ("execution", "Execution value"),
               ("relief_10s", "Raw relief rate"), ("relief_oe", "Relief above expected"),
               ("second_ball_oe", "Second balls above expected")]
    rows = []
    for col, lab in metrics:
        r, sb, n = split_half(q, "player_id", col, 10)
        rows.append((lab, r, sb, n))
    fig, fx, fy = frame(10.0, 6.0, "xClearance | Reliability",
                        "Full-sample reliability of player clearance metrics",
                        f"Split-half correlation, Spearman-Brown corrected, {rows[0][3]} players with 10+ qualifying clearances in each half.", src=SRC)
    a = plot_ax(fig, [0.30, 0.16, 0.62, 0.58])
    for i, (lab, r, sb, n) in enumerate(rows):
        c = CORAL if lab == "Relief above expected" else STEEL
        a.barh(-i, max(sb, 0.004), height=0.55, color=c)
        a.text(max(sb, 0.004) + 0.012, -i, f"{sb:.2f}", va="center", color=INK, fontsize=9.5, fontweight="bold")
    a.axvline(0.7, color=MUTED, ls="--", lw=1.1)
    a.text(0.69, 0.55, "0.7: common threshold for a reliable measure", ha="right", va="center", color=MUTED2, fontsize=8.8)
    a.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], color=INK, fontsize=9.5)
    a.set_xlim(0, 0.8)
    a.set_ylim(-len(rows) + 0.4, 0.9)
    a.grid(axis="x", color=HAIR, lw=0.6)
    a.tick_params(axis="y", length=0)
    save(fig, "fig4_reliability.png")
    return rows


def main():
    sc = pd.read_parquet(OUT / "scored.parquet")
    q = sc[sc["qualifies"]].copy()
    # Figure 1 is now fig1_model_timeline.png from section4_figs.py
    g = fig2_length(q)
    ab = fig3_markov()
    rel = fig4_reliability(q)
    print(g.round(1)); print(ab.round(1)); print(rel)


if __name__ == "__main__":
    main()
