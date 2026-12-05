"""Section 4 (Methods) figures for the xClearance article.

fig1_model_timeline.png   new Figure 1: the models placed on the timeline of a clearance
fig4_1 .. fig4_8          one figure per Methods subsection

Navy WA single-chart style, every number from out/opta.
Run:  python section4_figs.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle
from sklearn.metrics import roc_auc_score

from article_figs import IMG, OUT, SRC, save
from opta_charts import AMBER, CANVAS, CORAL, HAIR, INK, MUTED, MUTED2, PANEL, STEEL, TEAL, frame, plot_ax
from opta_model import PRE, POST, match_folds

GREY = "#6E7A86"


def fmt_pct(a, ticks):
    a.set_yticks(ticks, [f"{t:.0f}%" for t in ticks])


# ---------------------------------------------------------------- Figure 1, timeline
def fig1_timeline():
    ev = pd.read_csv(OUT / "model_eval.csv").set_index("model")["auc"]
    fig, fx, fy = frame(12.0, 7.4, "xClearance | How the model works",
                        "Five forecasts along the life of one clearance",
                        "Each model is pinned to the moment it forecasts from; the bracket shows the window it predicts.", src=SRC)
    a = fig.add_axes([0.04, 0.10, 0.92, 0.70])
    a.set_xlim(-0.6, 11.0)
    a.set_ylim(-4.6, 4.9)
    a.axis("off")
    # milestones (symbolic spacing, real labels)
    ms = [(0.0, "Cross", "0 s"), (1.6, "Clearance\nstruck", "~1 s"), (3.2, "Ball\nlands", "~3 s"),
          (6.2, "Relief\nwindow ends", "+10 s"), (7.4, "Second-ball\nwindow ends", "+12 s"), (10.2, "Shot\nwindow ends", "+25 s")]
    a.plot([-0.3, 10.6], [0, 0], color=MUTED2, lw=2.2, solid_capstyle="round", zorder=2)
    for x, lab, t in ms:
        a.scatter([x], [0], s=90, color=INK, zorder=4, edgecolor=CANVAS, lw=1.5)
        a.text(x, -0.38, t, ha="center", va="top", color=AMBER, fontsize=9.2, fontweight="bold")
        a.text(x, -0.82, lab, ha="center", va="top", color=MUTED2, fontsize=8.8, linespacing=1.15)

    def card(x, y, w, title, line, color, auc=None):
        a.add_patch(FancyBboxPatch((x, y), w, 0.95, boxstyle="round,pad=0.02,rounding_size=0.12",
                                   fc=PANEL, ec=color, lw=1.6, zorder=3))
        a.add_patch(Rectangle((x, y), 0.07, 0.95, color=color, zorder=4))
        a.text(x + 0.2, y + 0.66, title, color=INK, fontsize=10, fontweight="bold", va="center", zorder=5)
        a.text(x + 0.2, y + 0.3, line, color=MUTED2, fontsize=8.6, va="center", zorder=5)
        if auc is not None:
            a.text(x + w - 0.12, y + 0.66, f"AUC {auc:.2f}", color=color, fontsize=9, fontweight="bold",
                   ha="right", va="center", zorder=5)

    def bracket(x0, x1, y, color):
        a.plot([x0, x0, x1, x1], [y - 0.12, y, y, y - 0.12], color=color, lw=1.6, zorder=3)

    def drop(x, y0, y1, color):
        a.plot([x, x], [y0, y1], color=color, lw=1.1, ls=(0, (2, 2)), zorder=1)

    # models above the line: card at forecast moment, bracket = predicted window
    rows = [
        (0.0, 6.2, 3.55, "Delivery danger", "P(opponent shot within 10 s of the cross)", AMBER, ev["xDelivery"]),
        (1.6, 6.2, 2.1, "Situation forecast (pre)", "P(relief) knowing only what came before", STEEL, ev["xRelief_pre"]),
        (3.2, 6.2, 0.65, "Execution forecast (post)", "P(relief) once the landing spot is known", TEAL, ev["xRelief_post"]),
    ]
    for x0, x1, y, t, l, c, auc in rows:
        drop(x0, 0.1, y, c)
        bracket(x0, x1, y + 1.17, c)
        card(x0, y, 3.75, t, l, c)
    # models below the line
    low = [
        (3.2, 7.4, -2.55, "Second ball", "Who makes the first controlled action", CORAL, ev["xPass_clear"]),
        (1.6, 10.2, -4.0, "Shot risk + Markov chain", "Opponent shot within 25 s; 12 states", CORAL, ev["xShot_25s"]),
    ]
    for x0, x1, y, t, l, c, auc in low:
        drop(x0, -1.5, y - 0.22, c)
        a.plot([x0, x0, x1, x1], [y - 0.34, y - 0.22, y - 0.22, y - 0.34], color=c, lw=1.6)
        card(x0 + 0.25, y, 3.75, t, l, c)
    # derived values, right side
    dx = 7.25
    a.text(dx, 3.85, "WHAT THE PLAYER IS CREDITED WITH", color=MUTED2, fontsize=8.4, fontweight="bold")
    vals = [("Execution value", "post - pre", TEAL, "what the landing spot added"),
            ("Relief above expected", "outcome - pre", STEEL, "the whole clearance, luck included"),
            ("Second balls above expected", "won - forecast", CORAL, "the loose-ball contest")]
    for i, (n, f, c, d) in enumerate(vals):
        y = 3.3 - i * 0.62
        a.scatter([dx + 0.08], [y], s=42, color=c, marker="s")
        a.text(dx + 0.3, y, n, color=INK, fontsize=9.6, fontweight="bold", va="center")
        a.text(dx + 0.3, y - 0.27, f"{f}: {d}", color=MUTED2, fontsize=8.4, va="center")
    save(fig, "fig1_model_timeline.png")


# ---------------------------------------------------------------- 4.1 decomposition
LANE = {"Wide L": "wide left", "Wide R": "wide right", "Central": "centrally", "HS L": "in the left half-space", "HS R": "in the right half-space", "Half-space": "in a half-space", "Wide": "wide"}
def fig4_1(q):
    band = q[(q["xRelief_pre"].between(0.766, 0.772)) & (~q["out_of_play"].astype(bool))]
    good = band[(band["relief_10s"] == 1)].assign(d=lambda d: (d["xRelief_post"] - 0.93).abs()).nsmallest(1, "d").iloc[0]
    bad = band[(band["relief_10s"] == 0)].assign(d=lambda d: (d["xRelief_post"] - 0.55).abs()).nsmallest(1, "d").iloc[0]
    fig, fx, fy = frame(10.0, 6.6, "xClearance | 3.1 The decomposition",
                        "Two clearances from the same situation",
                        "Both start with the same forecast. Where the ball lands splits them; the outcome then credits or debits the player.",
                        src=SRC)
    a = plot_ax(fig, [0.09, 0.15, 0.62, 0.60])
    xs = [0, 1, 2]
    for r, c, lab in [(good, TEAL, "A"), (bad, CORAL, "B")]:
        ys = [r["xRelief_pre"] * 100, r["xRelief_post"] * 100, r["relief_10s"] * 100]
        a.plot(xs, ys, "-o", color=c, lw=2.6, ms=8, zorder=3)
        for k, (x, y) in enumerate(zip(xs, ys)):
            if lab == "B" and k == 0:
                continue
            a.annotate(f"{y:.0f}%", (x, y), xytext=(10, 6 if lab == "A" else -16), textcoords="offset points",
                       color=INK, fontsize=9.5, fontweight="bold")
    a.set_xticks(xs, ["Before the strike\n(pre)", "After it lands\n(post)", "Outcome\n(relief within 10 s)"])
    a.set_xlim(-0.3, 2.45)
    a.set_ylim(-5, 108)
    fmt_pct(a, [0, 25, 50, 75, 100])
    a.grid(axis="y", color=HAIR, lw=0.6)
    a.set_ylabel("Probability of relief", color=MUTED2)
    # side panel
    s = fig.add_axes([0.74, 0.15, 0.23, 0.60]); s.axis("off"); s.set_xlim(0, 1); s.set_ylim(0, 1)
    for i, (r, c, lab) in enumerate([(good, TEAL, "Clearance A"), (bad, CORAL, "Clearance B")]):
        y0 = 0.95 - i * 0.5
        ex = (r["xRelief_post"] - r["xRelief_pre"]) * 100
        oe = (r["relief_10s"] - r["xRelief_pre"]) * 100
        s.text(0, y0, lab, color=c, fontsize=11, fontweight="bold", va="top")
        s.text(0, y0 - 0.08, f"{r['length']:.0f} m, lands {LANE.get(str(r['lane']), str(r['lane']).lower())}"
               + (", out of play" if r["out_of_play"] else ""), color=MUTED2, fontsize=8.8, va="top")
        s.text(0, y0 - 0.19, f"Execution  {ex:+.0f} pts", color=INK, fontsize=10, va="top")
        s.text(0, y0 - 0.28, f"Relief above expected  {oe:+.0f} pts", color=INK, fontsize=10, va="top")
    save(fig, "fig4_1_decomposition.png")
    return good, bad


# ---------------------------------------------------------------- 4.2 feature groups
GROUPS = {
    "Start location": ["zone", "x", "y", "dist_goal", "clear_far_side", "clear_y_rel", "ball_from_target"],
    "Delivery": ["delivery", "delivery_action", "delivery_x", "delivery_y", "delivery_end_x", "delivery_end_y",
                 "del_from_byline", "del_cutback", "del_cross_face", "del_chipped", "del_long", "cross_quality"],
    "Contact": ["delivery_dt", "first_contact", "headed", "body", "contested", "gk_clear", "gk_touch", "gk_zone"],
    "Pressure": ["opp_box_5s", "siege_15s", "opp_shots_60s", "del_recent_60s"],
    "Game context": ["score_diff", "minute", "competition", "season", "def_home"],
    "Team priors": ["def_relief_prior", "att_repressure_prior", "def_sb_prior", "att_sb_concede_prior"],
    "Landing (execution)": ["land_x", "land_y", "land_dist", "length", "angle", "abs_angle", "gain_x",
                            "land_in_own_third", "land_dist_sideline", "lane", "out_of_play", "land_switch", "land_y_rel"],
}


def fig4_2():
    assert set(sum(GROUPS.values(), [])) == set(POST), set(POST) ^ set(sum(GROUPS.values(), []))
    share = {}
    for m in ["xRelief_pre", "xRelief_post"]:
        g = pd.read_csv(OUT / f"importance_{m}.csv", index_col=0)["gain"]
        g = g / g.sum() * 100
        share[m] = {k: g.reindex(v).fillna(0).sum() for k, v in GROUPS.items()}
    df = pd.DataFrame(share)
    fig, fx, fy = frame(10.0, 6.4, "xClearance | 3.2 Features",
                        "What each relief model leans on",
                        f"Share of total split gain by feature group. Situation model: {len(PRE)} features; "
                        f"execution model adds {len(POST) - len(PRE)}.", src=SRC)
    a = plot_ax(fig, [0.25, 0.14, 0.68, 0.60])
    order = list(GROUPS)[::-1]
    y = np.arange(len(order))
    a.barh(y + 0.19, df.loc[order, "xRelief_pre"], height=0.36, color=STEEL, label="Situation (pre)")
    a.barh(y - 0.19, df.loc[order, "xRelief_post"], height=0.36, color=TEAL, label="Execution (post)")
    for yy, k in zip(y, order):
        for off, m, c in [(0.19, "xRelief_pre", MUTED2), (-0.19, "xRelief_post", INK)]:
            v = df.loc[k, m]
            if v > 0:
                a.text(v + 0.8, yy + off, f"{v:.0f}%", va="center", color=c, fontsize=8.8)
    a.set_yticks(y, order, color=INK, fontsize=9.6)
    a.tick_params(axis="y", length=0)
    a.set_xlim(0, 80)
    a.set_xticks([0, 20, 40, 60, 80], ["0%", "20%", "40%", "60%", "80%"])
    a.grid(axis="x", color=HAIR, lw=0.6)
    a.legend(frameon=False, loc="upper right", fontsize=9.3, labelcolor=INK)
    save(fig, "fig4_2_feature_groups.png")
    return df


# ---------------------------------------------------------------- 4.3 validation folds
def fig4_3(q):
    fold, inner = match_folds(q["match_id"].unique())
    q = q.assign(fold=q["match_id"].map(fold))
    aucs = [(roc_auc_score(g["relief_10s"], g["xRelief_post"]), roc_auc_score(g["relief_10s"], g["xRelief_pre"]),
             g["match_id"].nunique()) for _, g in q.groupby("fold")]
    fig, fx, fy = frame(10.0, 6.2, "xClearance | 3.3 Learning and validation",
                        "Every forecast comes from a model that never saw the match",
                        "Matches are split into five folds. Each fold is scored by a model trained on the other four, "
                        "which stops early on its own 15% inner hold-out.", src=SRC)
    a = fig.add_axes([0.06, 0.13, 0.90, 0.62]); a.axis("off")
    a.set_xlim(-1.3, 7.7); a.set_ylim(-0.6, 5.7)
    for i in range(5):
        y = 4.4 - i
        a.text(-1.2, y + 0.3, f"Fold {i + 1}", color=INK, fontsize=10, fontweight="bold", va="center")
        for j in range(5):
            x = j * 1.0
            if i == j:
                a.add_patch(Rectangle((x, y), 0.94, 0.6, color=CORAL))
            else:
                a.add_patch(Rectangle((x, y), 0.94 * 0.85, 0.6, color=TEAL))
                a.add_patch(Rectangle((x + 0.94 * 0.85, y), 0.94 * 0.15, 0.6, color=AMBER))
        post, pre, n = aucs[i]
        a.text(5.15, y + 0.3, f"{n} matches", color=MUTED2, fontsize=9, va="center")
        a.text(6.65, y + 0.3, f"{post:.3f}", color=TEAL, fontsize=10, fontweight="bold", va="center", ha="right")
        a.text(7.55, y + 0.3, f"{pre:.3f}", color=STEEL, fontsize=10, fontweight="bold", va="center", ha="right")
    a.text(6.65, 5.25, "AUC post", color=MUTED2, fontsize=8.4, fontweight="bold", ha="right")
    a.text(7.55, 5.25, "AUC pre", color=MUTED2, fontsize=8.4, fontweight="bold", ha="right")
    for k, (c, lab) in enumerate([(TEAL, "Training matches"), (AMBER, "Inner hold-out (early stopping)"),
                                  (CORAL, "Scored, never seen")]):
        a.add_patch(Rectangle((k * 2.35, -0.45), 0.22, 0.22, color=c))
        a.text(k * 2.35 + 0.32, -0.34, lab, color=INK, fontsize=9, va="center")
    save(fig, "fig4_3_folds.png")
    return aucs


# ---------------------------------------------------------------- 4.4 team priors
def fig4_4(sc):
    q = sc.sort_values(["date", "t"])
    last = q.groupby(["competition", "squad_id"]).agg(raw=("relief_10s", "mean"), n=("relief_10s", "size"),
                                                      prior=("def_relief_prior", "last"))
    mean = q["relief_10s"].mean()
    fig, fx, fy = frame(10.0, 6.6, "xClearance | 3.4 Team priors",
                        "Small team samples are pulled towards the league average",
                        f"Raw relief rate (all box clearances) against the prior entering each team's last match, k = 25. "
                        f"{len(last)} team-competitions; dot size = clearances.", src=SRC)
    a = plot_ax(fig, [0.10, 0.14, 0.84, 0.60])
    lo, hi = 50, 74
    a.plot([lo, hi], [lo, hi], color=MUTED, ls="--", lw=1)
    a.axhline(mean * 100, color=HAIR, lw=1)
    a.scatter(last["raw"] * 100, last["prior"] * 100, s=last["n"] / 5, color=TEAL, alpha=0.75, edgecolor=CANVAS, lw=0.6)
    a.text(hi - 0.3, hi - 1.2, "no shrinkage", color=MUTED2, fontsize=8.6, ha="right", rotation=0)
    a.text(lo + 0.3, mean * 100 + 0.4, f"league average {mean * 100:.1f}%", color=MUTED2, fontsize=8.6)
    a.set_xlim(lo, hi); a.set_ylim(lo, hi)
    a.set_xticks(range(lo, hi + 1, 4), [f"{t}%" for t in range(lo, hi + 1, 4)])
    a.set_yticks(range(lo, hi + 1, 4), [f"{t}%" for t in range(lo, hi + 1, 4)])
    a.set_xlabel("Raw relief rate, all box clearances", color=MUTED2)
    a.set_ylabel("Prior entering the team's last match", color=MUTED2)
    a.grid(color=HAIR, lw=0.4, alpha=0.6)
    save(fig, "fig4_4_team_priors.png")
    return last


# ---------------------------------------------------------------- 4.5 distillation
def fig4_5(q):
    fig, fx, fy = frame(10.0, 6.4, "xClearance | 3.5 Distillation",
                        "Training on probabilities instead of 0s and 1s",
                        "The situation model learns from the execution model's out-of-fold forecasts: the same average, "
                        "far less noise. Test AUC rose from 0.571 to 0.579.", src=SRC)
    a = plot_ax(fig, [0.09, 0.15, 0.86, 0.58])
    bins = np.linspace(0, 1, 51)
    h, _ = np.histogram(q["xRelief_post"], bins=bins)
    a.bar(bins[:-1] * 100 + 1, h / len(q) * 100, width=1.8, color=TEAL, label="Soft target: execution forecast")
    r1 = q["relief_10s"].mean() * 100
    for x, v in [(0, 100 - r1), (100, r1)]:
        a.bar(x, 12, width=1.8, color=GREY)
        a.annotate(f"{v:.0f}% of hard labels", (x, 12), xytext=(x + (6 if x == 0 else -6), 12.6),
                   ha="left" if x == 0 else "right", color=MUTED2, fontsize=9,
                   arrowprops=dict(arrowstyle="-", color=MUTED2, lw=0.8))
    a.text(100, 11.4, "cut", color=CANVAS, fontsize=7, ha="center")
    a.text(0, 11.4, "cut", color=CANVAS, fontsize=7, ha="center")
    a.set_xlim(-3, 103); a.set_ylim(0, 15.5)
    a.set_xticks([0, 25, 50, 75, 100], ["0", "0.25", "0.50", "0.75", "1"])
    fmt_pct(a, [0, 4, 8, 12])
    a.set_xlabel("Training target", color=MUTED2)
    a.set_ylabel("Share of clearances", color=MUTED2)
    a.grid(axis="y", color=HAIR, lw=0.6)
    from matplotlib.patches import Patch
    a.legend(handles=[Patch(color=GREY, label="Hard target: relief 0 or 1 (bars cut)"),
                      Patch(color=TEAL, label="Soft target: execution forecast")],
             frameon=False, loc="upper center", fontsize=9.3, labelcolor=INK)
    save(fig, "fig4_5_distillation.png")


# ---------------------------------------------------------------- 4.6 shot model
def fig4_6(sc):
    d = sc.dropna(subset=["land_dist"]).copy()
    bins = [0, 6, 12, 18, 24, 30, 36, 45, 200]
    labs = ["0-6", "6-12", "12-18", "18-24", "24-30", "30-36", "36-45", "45+"]
    d["b"] = pd.cut(d["land_dist"], bins, labels=labs, right=False)
    g = d.groupby(["b", "qualifies"], observed=True)["shot_25s"].agg(["mean", "size"]).reset_index()
    fig, fx, fy = frame(10.0, 6.4, "xClearance | 3.6 The 25-second shot model",
                        "Clearances that stay in the box still teach the shot model",
                        f"Opponent shot within 25 s by landing distance from goal, all {len(sc):,} box clearances. "
                        "Trained on all, evaluated on qualifying only.", src=SRC)
    a = plot_ax(fig, [0.09, 0.16, 0.86, 0.58])
    x = {l: i for i, l in enumerate(labs)}
    for qv, c, lab in [(False, GREY, "Not qualifying (back in the box or short)"), (True, TEAL, "Qualifying")]:
        s = g[(g["qualifies"] == qv) & (g["size"] >= 40)]
        xx = [x[b] + (0.2 if qv else -0.2) for b in s["b"]]
        a.bar(xx, s["mean"] * 100, width=0.38, color=c, label=lab)
        for xi, v in zip(xx, s["mean"] * 100):
            a.text(xi, v + 0.8, f"{v:.0f}", ha="center", color=INK if qv else MUTED2, fontsize=8.5)
    a.set_xticks(range(len(labs)), labs)
    a.set_xlabel("Landing distance from goal (m)", color=MUTED2)
    a.set_ylim(0, 60)
    fmt_pct(a, [0, 20, 40, 60])
    a.grid(axis="y", color=HAIR, lw=0.6)
    a.legend(frameon=False, loc="upper right", fontsize=9.3, labelcolor=INK)
    save(fig, "fig4_6_shot_model.png")
    return g


# ---------------------------------------------------------------- 4.7 Markov
NAMES = {"D-BOX": "Us, box", "D-D3-W": "Us, wide", "D-D3-H": "Us, half-space", "D-D3-C": "Us, central",
         "O-BOX": "Them, box", "O-D3-W": "Them, wide", "O-D3-H": "Them, half-space", "O-D3-C": "Them, central",
         "CORNER_AG": "Corner against", "SP_AG": "Set piece against", "SHOT": "Shot", "RELIEF": "Relief"}


def fig4_7():
    m = pd.read_csv(OUT / "markov_matrix.csv", index_col=0) * 100
    m = m.drop(index=["SHOT", "RELIEF"], errors="ignore")
    fig, fx, fy = frame(11.0, 7.6, "xClearance | 3.7 The Markov chain",
                        "Where play goes next, state by state",
                        "Transition probabilities between the 12 states after a clearance (row = from, column = to). "
                        "Shot and relief absorb.", src=SRC)
    a = fig.add_axes([0.17, 0.10, 0.78, 0.55])
    cmap = LinearSegmentedColormap.from_list("m", [PANEL, STEEL, AMBER])
    a.imshow(m.values, cmap=cmap, vmin=0, vmax=60, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.values[i, j]
            if v >= 0.5:
                a.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8.4,
                       color=CANVAS if v > 35 else INK, fontweight="bold" if v > 20 else "normal")
    a.set_xticks(range(m.shape[1]), [NAMES[c] for c in m.columns], rotation=40, ha="left", color=INK, fontsize=8.8)
    a.xaxis.tick_top()
    a.set_yticks(range(m.shape[0]), [NAMES[c] for c in m.index], color=INK, fontsize=9)
    a.axvline(9.5, color=CANVAS, lw=3)
    for s in a.spines.values():
        s.set_visible(False)
    a.tick_params(length=0)
    save(fig, "fig4_7_markov_matrix.png")
    return m


# ---------------------------------------------------------------- 4.8 shrinkage
def fig4_8():
    p = pd.read_csv(OUT / "players_shrunk.csv")
    p = p[p["clearances"] >= 20]
    fig, fx, fy = frame(10.0, 6.6, "xClearance | 3.8 Player metrics",
                        "Player scores are shrunk hard towards zero",
                        f"Relief above expected per 100 clearances, raw against empirical-Bayes shrunk. {len(p):,} ranked players "
                        "(20+ qualifying clearances); colour = sample size.", src=SRC)
    a = plot_ax(fig, [0.10, 0.14, 0.78, 0.60])
    cmap = LinearSegmentedColormap.from_list("n", [GREY, TEAL, AMBER])
    sc = a.scatter(p["relief_oe_per100"], p["relief_oe_shrunk100"], c=np.log10(p["clearances"]), cmap=cmap,
                   s=16, alpha=0.8, edgecolor="none", vmin=np.log10(20), vmax=2.0)
    lim = 40
    a.plot([-lim, lim], [-lim, lim], color=MUTED, ls="--", lw=1)
    a.axhline(0, color=HAIR, lw=0.8); a.axvline(0, color=HAIR, lw=0.8)
    a.text(lim - 1, lim - 4, "no shrinkage", color=MUTED2, fontsize=8.6, ha="right")
    a.set_xlim(-lim, lim)
    yl = max(abs(p["relief_oe_shrunk100"]).max() * 1.15, 6)
    a.set_ylim(-yl, yl)
    a.set_xlabel("Raw relief above expected (pts per 100)", color=MUTED2)
    a.set_ylabel("Shrunk (pts per 100)", color=MUTED2)
    a.grid(color=HAIR, lw=0.4, alpha=0.6)
    cax = fig.add_axes([0.905, 0.14, 0.014, 0.60])
    cb = fig.colorbar(sc, cax=cax)
    cb.set_ticks(np.log10([20, 30, 50, 100]), labels=["20", "30", "50", "100"])
    cb.ax.tick_params(colors=MUTED2, labelsize=8.4, length=0)
    cb.outline.set_visible(False)
    save(fig, "fig4_8_shrinkage.png")
    return p


def main():
    sc = pd.read_parquet(OUT / "scored.parquet")
    q = sc[sc["qualifies"]].copy()
    fig1_timeline()
    g, b = fig4_1(q)
    print("4.1", g[["xRelief_pre", "xRelief_post", "relief_10s", "length", "lane"]].to_dict(),
          b[["xRelief_pre", "xRelief_post", "relief_10s", "length", "lane"]].to_dict())
    print(fig4_2().round(1))
    print("4.3", [(round(a, 3), round(b, 3), n) for a, b, n in fig4_3(q)])
    last = fig4_4(sc); print("4.4 raw sd", last["raw"].std().round(4), "prior sd", last["prior"].std().round(4))
    fig4_5(q)
    print(fig4_6(sc).round(3))
    fig4_7()
    p = fig4_8(); print("4.8 raw sd", p["relief_oe_per100"].std().round(2), "shrunk sd", p["relief_oe_shrunk100"].std().round(2))


if __name__ == "__main__":
    main()
