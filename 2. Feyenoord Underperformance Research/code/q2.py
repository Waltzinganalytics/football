import sys
from wa import *

sh = pd.read_parquet(G + "/shots.parquet")
Q = pd.read_csv(SP + "/q_team_match.csv")
p1, p2 = fm.iloc[:9], fm.iloc[9:]
# opponent norms from their matches NOT against Feyenoord
oth = TM[~TM.match_id.isin(fm.match_id)]
norm = oth.groupby("team").agg(o_ppg=("pts", "mean"), o_xg=("attack_xg", "mean"), o_xga=("attack_xg_against", "mean"), o_xpts=("xpts", "mean"))
norm["o_xgd"] = norm.o_xg - norm.o_xga
f = fm.merge(norm, left_on="opp", right_index=True)
f["pos"] = f.opp.map(TT["pos"])
f["adj_for"] = f.attack_xg - f.o_xga; f["adj_against"] = f.attack_xg_against - f.o_xg
f1, f2 = f.iloc[:9], f.iloc[9:]
sid = TM.drop_duplicates("team").set_index("team").squad_id


def q2_opp_strength():
    w, h = 14, 8.4 + DH
    fig, bg = setup(w, h, "Q2 | opposition", "How strong were Feyenoord's opponents?",
                    "Each opponent's xG difference per match in their other league matches (not against Feyenoord), and their current league position.")
    strip(bg, C, w, h, [("Opponent xG difference", f1.o_xgd.mean(), f2.o_xgd.mean(), -1, "{:+.2f}", "abs"), ("Opponent points per match", f1.o_ppg.mean(), f2.o_ppg.mean(), -1, "{:.2f}", "pct"),
                        ("Opponent league position", f1.pos.mean(), f2.pos.mean(), 1, "{:.1f}", "abs1"), ("Top-4 opponents", (f1.pos <= 4).sum(), (f2.pos <= 4).sum(), -1, "{:.0f}", "abs0")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.3); clean(a, "y"); shade_last6(a); x = np.arange(15)
    cols = [C["CORAL"] if v > 0.3 else (C["GOLD"] if v > -0.3 else C["MUTED"]) for v in f.o_xgd]
    a.bar(x, f.o_xgd, 0.6, color=cols); a.axhline(0, color=C["MUTED2"], lw=1)
    for i, r in f.iterrows(): a.text(i, r.o_xgd + (0.08 if r.o_xgd >= 0 else -0.16), f"{int(r.pos)}", ha="center", fontsize=10, color=C["CREAM"], **B(10, C["CREAM"]))
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5); a.set_ylim(-1.75, 1.45)
    a.set_ylabel("Opponent xG difference per match", color=C["MUTED2"], fontsize=10)
    for k in (0, 9): a.hlines([f1.o_xgd.mean(), f2.o_xgd.mean()][k > 0], -0.5 if k == 0 else 8.5, 8.5 if k == 0 else 14.5, color=C["BLUE"] if k == 0 else C["CORAL"], lw=2, ls="--")
    bg.text(0.75, 0.98, "Number = opponent's current league position. Dashed line = period average. Coral = strong opponent, gold = middle, grey = weak.", fontsize=9, color=C["MUTED2"], va="center")
    save(fig, "q2_opposition_strength")


def q2_adjusted():
    w, h = 14, 9.2 + DH
    fig, bg = setup(w, h, "Q2 | adjusted for opponent", "Feyenoord's chances against what each opponent normally allows",
                    "Top: Feyenoord's xG minus the xG that opponent usually concedes. Bottom: xG against minus the xG that opponent usually creates.")
    strip(bg, C, w, h, [("xG above opponent norm", f1.adj_for.mean(), f2.adj_for.mean(), 1, "{:+.2f}", "abs"), ("xG against above opponent norm", f1.adj_against.mean(), f2.adj_against.mean(), -1, "{:+.2f}", "abs"),
                        ("Raw xG for", f1.attack_xg.mean(), f2.attack_xg.mean(), 1, "{:.2f}", "pct")])
    x = np.arange(15)
    for k, (col_, lab, b0, good) in enumerate([("adj_for", "ATTACK: XG ABOVE WHAT THE OPPONENT USUALLY ALLOWS", 4.5, 1), ("adj_against", "DEFENCE: XG AGAINST ABOVE WHAT THE OPPONENT USUALLY CREATES", 1.65, -1)]):
        a = pax(fig, w, h, 1.1, b0, 12.2, 2.35); clean(a, "y"); shade_last6(a)
        v = f[col_].values; cols = [C["TEAL"] if (vi * good) > 0 else C["CORAL"] for vi in v]
        a.bar(x, v, 0.6, color=cols); a.axhline(0, color=C["MUTED2"], lw=1)
        for i, vi in enumerate(v): a.text(i, vi + (0.1 if vi >= 0 else -0.25), f"{vi:+.1f}".replace("-", "−"), ha="center", fontsize=8.5, color=C["MUTED2"])
        a.set_ylim(-2.2, 2.6); a.set_xlim(-0.5, 14.5); a.set_xticks(x); a.set_xticklabels(match_labels() if k else [""] * 15, fontsize=8.5, color=C["CREAM"])
        lbl(a, -0.4, 2.25, lab, 9.5, C["MUTED2"])
    save(fig, "q2_opponent_adjusted")


def q2_schedule_scatter():
    w, h = 12, 10.2
    fig, bg = setup(w, h, "Q2 | opponent strength and performance", "Opponent strength against Feyenoord's xG difference",
                    "Every Feyenoord match. Further right = stronger opponent. Higher = better Feyenoord performance on attack-level xG.")
    a = pax(fig, w, h, 1.2, 1.25, 9.8, 6.8); clean(a, "both")
    xd = f.attack_xg - f.attack_xg_against
    m, c = np.polyfit(f.o_xgd, xd, 1); xs = np.linspace(f.o_xgd.min() - .1, f.o_xgd.max() + .1, 10)
    a.plot(xs, m * xs + c, color=C["MUTED"], lw=1.5, ls="--")
    for i, r in f.iterrows():
        col = C["BLUE"] if i < 9 else C["CORAL"]
        a.scatter(r.o_xgd, xd[i], s=150, color=col, edgecolor=C["CANVAS"], lw=1.2, zorder=3)
        a.text(r.o_xgd + 0.03, xd[i] + 0.07, f"{sn(r.opp)} {r.gf}-{r.ga}", fontsize=9, color=col, **(B(9, col) if i >= 9 else {}))
    a.axhline(0, color=C["MUTED2"], lw=1); a.set_xlabel("Opponent xG difference per match (other matches)", color=C["MUTED2"], fontsize=10)
    a.set_ylabel("Feyenoord xG difference in the match", color=C["MUTED2"], fontsize=10)
    a.text(0.02, 0.03, f"Trend: every +0.5 of opponent strength costs about {abs(m*0.5):.2f} xG difference", transform=a.transAxes, fontsize=9.5, color=C["MUTED2"])
    legend_items(bg, 0.75, 1.2, [("First 9", C["BLUE"], "dot"), ("Last 6", C["CORAL"], "dot")])
    save(fig, "q2_schedule_scatter")


def q2_opp_block():
    w, h = 13, 9.0 + DH
    oq = Q.merge(TM[["match_id", "squad_id", "team"]], on=["match_id", "squad_id"])
    on = oq[~oq.match_id.isin(fm.match_id)].groupby("team").rec_x.mean()
    vs = oq[oq.match_id.isin(fm.match_id) & (oq.squad_id != FID)].set_index("match_id").rec_x
    d = f[["match_id", "opp", "home"]].assign(vs=lambda x: x.match_id.map(vs), usual=lambda x: x.opp.map(on))
    d["diff"] = d.vs - d.usual; d1, d2 = d.iloc[:9], d.iloc[9:]
    fig, bg = setup(w, h, "Q2 | how opponents defended", "How high opponents won the ball against Feyenoord",
                    "Average height of opponents' ball recoveries (interceptions and loose-ball regains), metres from halfway in their own direction of play. Lower = deeper block.")
    strip(bg, C, w, h, [("Opponent recovery height", d1.vs.mean(), d2.vs.mean(), 0, "{:.1f}", "abs1"), ("Against their own norm", d1["diff"].mean(), d2["diff"].mean(), 0, "{:+.1f}", "abs1"),
                        ("Opponent possession", Q[Q.match_id.isin(FIRST) & (Q.squad_id != FID)].poss.mean(), Q[Q.match_id.isin(LAST) & (Q.squad_id != FID)].poss.mean(), 0, "{:.0f}%", "pp")])
    a = pax(fig, w, h, 2.6, 1.25, 9.6, h - 5.3); clean(a)
    y = np.arange(15)[::-1]
    for yi, (i, r) in zip(y, d.iterrows()):
        col = C["BLUE"] if i < 9 else C["CORAL"]
        a.plot([r.usual, r.vs], [yi, yi], color=col, lw=2.2, zorder=2)
        a.scatter(r.usual, yi, s=100, facecolor=C["CANVAS"], edgecolor=C["MUTED2"], lw=2, zorder=3); a.scatter(r.vs, yi, s=100, color=col, zorder=4)
        a.text(max(r.vs, r.usual) + 0.4, yi, f"{r['diff']:+.1f} m".replace("-", "−"), va="center", fontsize=9.5, color=col, **B(9.5, col))
    a.set_yticks(y); a.set_yticklabels([f"{sn(o)} ({'H' if hm else 'A'})" for o, hm in zip(d.opp, d.home)], fontsize=10, color=C["CREAM"])
    a.axhline(5.5, color=C["CORAL"], lw=1, ls="--"); a.set_xlabel("Recovery height (m from halfway, negative = own half)", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 0.98, [("Against Feyenoord", C["BLUE"], "dot"), ("Their usual", C["MUTED2"], "ring")], step=2.6)
    save(fig, "q2_opponent_block")


def q2_pressure():
    w, h = 14, 8.4 + DH
    q = Q[Q.squad_id == FID].set_index("match_id").loc[ORDER].reset_index()
    # opponent's usual pressure applied: share of THEIR opponents' passes under pressure in other matches
    qq = Q.merge(TM[["match_id", "squad_id", "team"]], left_on=["match_id", "opp_id"], right_on=["match_id", "squad_id"], suffixes=("", "_o"))
    usual = qq[~qq.match_id.isin(fm.match_id)].groupby("team").prs_share.mean()
    q["opp_usual"] = fm.opp.map(usual).values
    q1_, q2_ = q.iloc[:9], q.iloc[9:]
    fig, bg = setup(w, h, "Q2 | pressure", "How much pressure Feyenoord played under",
                    "Share of Feyenoord passes made under pressure (IMPECT pressure above zero), against the pressure each opponent usually applies.")
    strip(bg, C, w, h, [("Passes under pressure", q1_.prs_share.mean(), q2_.prs_share.mean(), -1, "{:.0f}%", "pp"), ("Opponent's usual", q1_.opp_usual.mean(), q2_.opp_usual.mean(), 0, "{:.0f}%", "pp"),
                        ("Completion under pressure", q1_.prs_cmp.mean(), q2_.prs_cmp.mean(), 1, "{:.0f}%", "pp"), ("Overall completion", q1_.cmp.mean(), q2_.cmp.mean(), 1, "{:.0f}%", "pp")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.3); clean(a, "y"); shade_last6(a); x = np.arange(15)
    a.plot(x, q.prs_share * 100, color=C["CORAL"], lw=2.6, marker="o", ms=6, label="Feyenoord passes under pressure")
    a.plot(x, q.opp_usual * 100, color=C["MUTED2"], lw=1.8, ls="--", marker="o", ms=4, label="Opponent's usual pressure")
    a.plot(x, q.prs_cmp * 100 - 30, color=C["BLUE"], lw=0)  # spacer
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5)
    a.set_ylabel("% of passes under pressure", color=C["MUTED2"], fontsize=10); a.legend(loc="upper left", frameon=False, fontsize=9.5, labelcolor=C["CREAM"])
    save(fig, "q2_pressure")


def q2_possession():
    w, h = 14, 8.4 + DH
    q = Q[Q.squad_id == FID].set_index("match_id").loc[ORDER].reset_index(); q1_, q2_ = q.iloc[:9], q.iloc[9:]
    lg = Q.groupby("squad_id")[["poss", "tilt"]].mean()
    fig, bg = setup(w, h, "Q2 | control", "Possession and field tilt, match by match",
                    "Possession = share of passes. Field tilt = share of all final-third passes in the match that were Feyenoord's.")
    strip(bg, C, w, h, [("Possession", q1_.poss.mean(), q2_.poss.mean(), 0, "{:.0f}%", "pp"), ("Field tilt", q1_.tilt.mean(), q2_.tilt.mean(), 1, "{:.0f}%", "pp"),
                        ("Final-third passes", q1_.f3_passes.mean(), q2_.f3_passes.mean(), 0, "{:.0f}", "pct")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.3); clean(a, "y"); shade_last6(a); x = np.arange(15)
    a.bar(x - .19, q.poss * 100, .36, color=C["BLUE"], label="Possession"); a.bar(x + .19, q.tilt * 100, .36, color=C["TEAL"], label="Field tilt")
    a.axhline(50, color=C["MUTED2"], lw=1, ls="--"); a.set_ylim(0, 100)
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5); a.set_ylabel("%", color=C["MUTED2"], fontsize=10)
    a.legend(loc="upper right", frameon=False, fontsize=9.5, labelcolor=C["CREAM"], ncol=2)
    save(fig, "q2_possession_tilt")


def q2_phase_against():
    w, h = 14, 8.0 + DH
    s = sh[sh.squad_against == FID]; PH = [("IN_POSSESSION", "Settled possession"), ("ATTACKING_TRANSITION", "Transition"), ("SECOND_BALL", "Second ball"), ("SET_PIECE", "Set piece")]
    v = lambda ms, ph, n: s[s.match_id.isin(ms) & (s.phase == ph)].m1.sum() / n
    fig, bg = setup(w, h, "Q2 | how opponents created", "Shot xG against Feyenoord by phase of play",
                    "Per match. Where did the extra danger against Feyenoord come from in the last 6?")
    strip(bg, C, w, h, [(lab, v(FIRST, ph, 9), v(LAST, ph, 6), -1, "{:.2f}", "pct") for ph, lab in PH])
    a = pax(fig, w, h, 1.1, 1.85, 11.8, 3.9); clean(a, "y"); x = np.arange(4)
    v1 = [v(FIRST, ph, 9) for ph, _ in PH]; v2 = [v(LAST, ph, 6) for ph, _ in PH]
    lgv = [sh[sh.phase == ph].m1.sum() / 268 for ph, _ in PH]
    for k, (vv, col) in enumerate([(v1, C["BLUE"]), (v2, C["CORAL"]), (lgv, C["MUTED"])]):
        a.bar(x - 0.27 + k * 0.27, vv, 0.25, color=col)
        for xi, vi in zip(x - 0.27 + k * 0.27, vv): a.text(xi, vi + 0.01, f"{vi:.2f}", ha="center", fontsize=9, color=col)
    a.set_xticks(x); a.set_xticklabels([l for _, l in PH], fontsize=10.5, color=C["CREAM"]); a.set_ylabel("Shot xG against per match", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 1.2, [("First 9", C["BLUE"], "bar"), ("Last 6", C["CORAL"], "bar"), ("League average", C["MUTED"], "bar")])
    save(fig, "q2_phase_against")


def q2_top_bottom():
    w, h = 13, 8.0
    f["half"] = np.where(f.pos <= 9, "Top 9 opponent", "Bottom 9 opponent")
    fig, bg = setup(w, h, "Q2 | who they played", "Results against the top and bottom half of the table",
                    "Opponents split by current league position. Count of matches in brackets.")
    groups = [(hf, per, g) for hf in ["Top 9 opponent", "Bottom 9 opponent"] for per, g in [("First 9", f1[f1.pos <= 9] if hf.startswith("Top") else f1[f1.pos > 9]), ("Last 6", f2[f2.pos <= 9] if hf.startswith("Top") else f2[f2.pos > 9])]]
    a = pax(fig, w, h, 1.0, 1.25, 11.3, 4.6); clean(a, "y")
    mets = [("Points", "pts"), ("xPts", "xpts"), ("xG for", "attack_xg"), ("xG against", "attack_xg_against")]; x = np.arange(4)
    cols = [C["BLUE"], C["CORAL"], "#8FB3C6", "#F2B08F"]
    for k, (hf, per, g) in enumerate(groups):
        vv = [g[m].mean() if len(g) else 0 for _, m in mets]; xx = x - 0.3 + k * 0.2
        a.bar(xx, vv, 0.19, color=cols[k], label=f"{hf}, {per.lower()} ({len(g)})")
        for xi, vi in zip(xx, vv): a.text(xi, vi + 0.05, f"{vi:.1f}", ha="center", fontsize=8.5, color=C["MUTED2"])
    a.set_ylim(0, 3.7); a.set_xticks(x); a.set_xticklabels([m for m, _ in mets], fontsize=10.5, color=C["CREAM"]); a.legend(loc="upper right", frameon=False, fontsize=9.5, labelcolor=C["CREAM"], ncol=2)
    save(fig, "q2_top_bottom")


for fn in (q2_opp_strength, q2_adjusted, q2_schedule_scatter, q2_opp_block, q2_pressure, q2_possession, q2_phase_against, q2_top_bottom):
    if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]: fn()
