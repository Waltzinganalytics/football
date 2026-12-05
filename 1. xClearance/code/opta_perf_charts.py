"""Opta xClearance, Model Performance Visuals (14–18) in Navy Waltzing Analytics Style.

One visual per PNG, zero overlapping labels, computed directly from out-of-fold predictions
in out/opta/scored.parquet, model_eval.csv, and importance_*.csv.

Run:  python opta_perf_charts.py
Out:  Visuals/opta/14_perf_*.png .. 18_perf_*.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score, roc_curve

from wa_style import (CANVAS, CORAL, HAIR, INK, MUTED, MUTED2, POS_COLOR, SANS,  # noqa: E402
                      draw_footer, draw_masthead, setup_figure)

OUT = Path(__file__).parent / "out" / "opta"
VIS = Path(__file__).parent / "visuals"
TEAL = POS_COLOR["DEF"]   # #1FA88C
STEEL = POS_COLOR["MID"]  # #5B8AC9
AMBER = "#F5A623"
PURPLE = "#8B7EC8"

SRC = "Data: Opta open-play events, NED & BEL 1st/2nd tiers 2024–2027 (5-fold GroupKFold OOF) | Model: WA Box Relief"
DATE = "Marc Lamberts | Created on 04-12-2026"


def save(fig, name):
    VIS.mkdir(parents=True, exist_ok=True)
    fig.savefig(VIS / name, dpi=200, facecolor=CANVAS)
    plt.close(fig)
    print("saved", name)


def frame(w, h, eyebrow, title, sub):
    fig, ax, fx, fy = setup_figure(w, h, dpi=200)
    draw_masthead(fig, ax, fx, fy, eyebrow, title, sub, title_fontsize=17)
    draw_footer(fig, ax, fx, fy, SRC, DATE)
    return fig


def plot_ax(fig, rect):
    a = fig.add_axes(rect)
    a.set_facecolor(CANVAS)
    for s in a.spines.values():
        s.set_color(HAIR)
        s.set_linewidth(0.8)
    a.spines["top"].set_visible(False)
    a.spines["right"].set_visible(False)
    a.tick_params(colors=MUTED2, labelsize=8.8, length=3)
    return a


def chart_14_roc(df):
    q = df[df["qualifies"]]
    fig = frame(
        9.8, 7.0,
        "Opta Box Relief | 14 Model Discrimination (ROC)",
        "Out-of-fold ROC curves across the four clearance models",
        "5-fold match-grouped (GroupKFold) out-of-fold discrimination on 34,678 qualifying clearances.",
    )
    a = plot_ax(fig, [0.11, 0.14, 0.82, 0.64])
    specs = [
        ("xRelief_post", "relief_10s", "xRelief_post (10 s Relief)", TEAL),
        ("xPass_clear", "second_ball_won", "xPass_clear (2nd Ball Won)", AMBER),
        ("xShot_25s", "shot_25s", "xShot_25s (25 s Shot Risk)", CORAL),
        ("xRelief_pre", "relief_10s", "xRelief_pre (Pre-Clearance)", STEEL),
    ]
    for col, tgt, lbl, c in specs:
        sub = q[[col, tgt]].dropna()
        fpr, tpr, _ = roc_curve(sub[tgt].astype(int), sub[col])
        auc = roc_auc_score(sub[tgt].astype(int), sub[col])
        a.plot(fpr, tpr, lw=2.5, color=c, label=f"{lbl}, AUC {auc:.3f}")

    a.plot([0, 1], [0, 1], "--", color=MUTED, lw=1.1, label="Random baseline (AUC 0.500)")
    a.set_xlabel("False Positive Rate", color=MUTED2)
    a.set_ylabel("True Positive Rate", color=MUTED2)
    a.set_xlim(0, 1)
    a.set_ylim(0, 1.02)
    a.grid(color=HAIR, lw=0.6)
    a.legend(frameon=False, loc="lower right", fontsize=9.2, labelcolor=INK)
    save(fig, "14_perf_roc_curves.png")


def chart_15_brier_skill(ev):
    ev = ev.copy()
    ev["bss"] = (1.0 - ev["brier"] / ev["brier_base"]) * 100.0
    ev = ev.sort_values("bss", ascending=True)

    fig = frame(
        10.2, 6.6,
        "Opta Box Relief | 15 Brier Skill & Calibration",
        "All five models beat the competition base-rate baseline cleanly",
        "Brier Skill Score (% reduction in Brier error vs. league base rate), with Expected Calibration Error (ECE).",
    )
    a = plot_ax(fig, [0.17, 0.15, 0.76, 0.62])
    cols = [TEAL if b >= 10 else (AMBER if b >= 5 else STEEL) for b in ev["bss"]]
    bars = a.barh(ev["model"], ev["bss"], color=cols, height=0.58)
    for i, r in enumerate(ev.itertuples()):
        a.text(r.bss + 0.35, i, f"+{r.bss:.1f}%  (Brier {r.brier:.3f} vs {r.brier_base:.3f} | ECE {r.ece:.4f})",
               va="center", fontsize=8.5, color=INK, fontweight="bold")
    a.set_xlim(0, ev["bss"].max() * 1.68)
    a.set_xlabel("Brier Skill Score (% Improvement over League Baseline)", color=MUTED2)
    a.grid(axis="x", color=HAIR, lw=0.6)
    a.set_axisbelow(True)
    save(fig, "15_perf_brier_skill.png")


def feat_color(name):
    if name.startswith("land_") or name in ("length", "angle", "abs_angle", "gain_x", "out_of_play", "lane"):
        return TEAL, "Execution Geometry"
    if "prior" in name or name in ("competition", "season"):
        return PURPLE, "Team Prior / League"
    if name.startswith("del") or name == "cross_quality":
        return AMBER, "Delivery Context"
    return STEEL, "Box / Siege Context"


def chart_importance(csv_name, out_name, eyebrow, title, sub):
    imp = pd.read_csv(OUT / csv_name, index_col=0).head(12).iloc[::-1]
    imp_pct = imp["gain"] / imp["gain"].sum() * 100.0

    fig = frame(10.5, 6.8, eyebrow, title, sub)
    a = plot_ax(fig, [0.22, 0.14, 0.72, 0.58])
    cols = [feat_color(f)[0] for f in imp_pct.index]
    a.barh(imp_pct.index, imp_pct.values, color=cols, height=0.64)
    for i, v in enumerate(imp_pct.values):
        a.text(v + 0.35, i, f"{v:.1f}%", va="center", fontsize=8.5, color=INK, fontweight="bold")
    a.set_xlim(0, imp_pct.max() * 1.18)
    a.set_xlabel("Share of Top-12 Split Gain (%)", color=MUTED2)
    a.grid(axis="x", color=HAIR, lw=0.6)
    a.set_axisbelow(True)

    # Legend for feature groups
    seen = {}
    for f in imp_pct.index:
        c, lbl = feat_color(f)
        seen[lbl] = c
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in seen.values()]
    a.legend(handles, list(seen.keys()), frameon=False, loc="upper center",
             bbox_to_anchor=(0.45, 1.11), ncol=len(seen), fontsize=8.5, labelcolor=INK)
    save(fig, out_name)


def chart_18_league_consistency(df):
    q = df[df["qualifies"]].copy()
    rows = []
    for comp, g in q.groupby("competition"):
        auc_post = roc_auc_score(g["relief_10s"], g["xRelief_post"])
        sub_sb = g.dropna(subset=["second_ball_won", "xPass_clear"])
        auc_sb = roc_auc_score(sub_sb["second_ball_won"], sub_sb["xPass_clear"])
        auc_sh = roc_auc_score(g["shot_25s"], g["xShot_25s"])
        rows.append(dict(comp=comp, n=len(g), xRelief_post=auc_post, xPass_clear=auc_sb, xShot_25s=auc_sh))
    res = pd.DataFrame(rows).sort_values("xRelief_post", ascending=True)

    fig = frame(
        10.5, 6.8,
        "Opta Box Relief | 18 Cross-League Generalisation",
        "Model discrimination holds steady across all four competitions",
        "Out-of-fold ROC AUC by league for xRelief_post, xPass_clear, and xShot_25s.",
    )
    a = plot_ax(fig, [0.22, 0.14, 0.72, 0.58])
    y = np.arange(len(res))
    h = 0.25
    a.barh(y + h, res["xRelief_post"], h, color=TEAL, label="xRelief_post")
    a.barh(y, res["xPass_clear"], h, color=AMBER, label="xPass_clear")
    a.barh(y - h, res["xShot_25s"], h, color=CORAL, label="xShot_25s")
    for i, r in enumerate(res.itertuples()):
        a.text(r.xRelief_post + 0.006, i + h, f"{r.xRelief_post:.3f}", va="center", fontsize=8.2, color=TEAL, fontweight="bold")
        a.text(r.xPass_clear + 0.006, i, f"{r.xPass_clear:.3f}", va="center", fontsize=8.2, color=AMBER, fontweight="bold")
        a.text(r.xShot_25s + 0.006, i - h, f"{r.xShot_25s:.3f}", va="center", fontsize=8.2, color=CORAL, fontweight="bold")

    a.set_yticks(y)
    a.set_yticklabels([f"{r.comp}\n(n={r.n:,})" for r in res.itertuples()], color=INK, fontweight="bold")
    a.set_xlim(0.50, 0.80)
    a.set_xlabel("Out-of-Fold ROC AUC", color=MUTED2)
    a.grid(axis="x", color=HAIR, lw=0.6)
    a.set_axisbelow(True)
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.48, 1.11), ncol=3, fontsize=9.2, labelcolor=INK)
    save(fig, "18_perf_league_consistency.png")


def main():
    df = pd.read_parquet(OUT / "scored.parquet")
    ev = pd.read_csv(OUT / "model_eval.csv")

    chart_14_roc(df)
    chart_15_brier_skill(ev)
    chart_importance(
        "importance_xRelief_post.csv",
        "16_perf_feature_importance_relief.png",
        "Opta Box Relief | 16 Feature Drivers (xRelief_post)",
        "Landing distance, sideline proximity, and cross quality drive 10-second relief",
        "Top 12 LightGBM split-gain drivers for xRelief_post (grouped by feature family).",
    )
    chart_importance(
        "importance_xPass_clear.csv",
        "17_perf_feature_importance_second_ball.png",
        "Opta Box Relief | 17 Feature Drivers (xPass_clear)",
        "Clearance distance and upfield gain dictate who wins the second ball",
        "Top 12 LightGBM split-gain drivers for xPass_clear (second-ball recovery model).",
    )
    chart_18_league_consistency(df)


if __name__ == "__main__":
    main()
