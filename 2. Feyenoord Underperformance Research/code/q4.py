import sys, warnings
warnings.filterwarnings("ignore")
from wa import *

mv = pd.read_parquet(SP + "/moves_tagged.parquet"); p = pd.read_parquet(SP + "/passes_tagged.parquet")
sh = pd.read_parquet(G + "/shots.parquet"); Q = pd.read_csv(SP + "/q_team_match.csv")
LANES = ["Left wide", "Left half-space", "Centre", "Right half-space", "Right wide"]


def lane(y):  # IMPECT: y > 0 = left of the attacking team, y < 0 = right (checked against Read and Mármol)
    a = np.abs(y)
    return np.select([a <= 9.16, (a <= 20.16) & (y > 0), (a <= 20.16) & (y < 0), y > 0], ["Centre", "Left half-space", "Right half-space", "Left wide"], "Right wide")


E = mv[mv.f3_entry].copy(); E["lane5"] = lane(E.end_y.values)
BX = mv[mv.box_entry].copy(); BX["lane5"] = lane(BX.y.values)
fe = E[E.squad_id == FID].copy(); fe["per"] = fe.match_id.map(per_)
fb = BX[BX.squad_id == FID].copy(); fb["per"] = fb.match_id.map(per_)
s = sh[sh.squad_id == FID].copy(); s["per"] = s.match_id.map(per_)
teams = sorted(TM.team.unique())
tid = mv.groupby("team").squad_id.first()
LCOL = [C["BLUE"], "#8FB3C4", C["GOLD"], "#E8A88C", C["CORAL"]]


def entropy(v):
    q = v / v.sum(); q = q[q > 0]; return -(q * np.log2(q)).sum() / np.log2(len(LANES))


def shares(d):
    return d.lane5.value_counts(normalize=True).reindex(LANES).fillna(0)


def q4_entry_lanes():
    w, h = 14, 8.4 + DH
    s1, s2, lg = shares(fe[fe.per == "f"]), shares(fe[fe.per == "l"]), shares(E)
    fig, bg = setup(w, h, "Q4 | routes", "Where Feyenoord entered the final third",
                    "Share of completed passes and carries into the final third by the lane they ended in. Lanes from Feyenoord's point of view.")
    strip(bg, C, w, h, [("Through the wide lanes", s1[[LANES[0], LANES[4]]].sum(), s2[[LANES[0], LANES[4]]].sum(), -1, "{:.0f}%", "pp"),
                        ("Through the half-spaces", s1[[LANES[1], LANES[3]]].sum(), s2[[LANES[1], LANES[3]]].sum(), 1, "{:.0f}%", "pp"),
                        ("Through the centre", s1["Centre"], s2["Centre"], 1, "{:.0f}%", "pp"),
                        ("Entries per match", len(fe[fe.per == "f"]) / 9, len(fe[fe.per == "l"]) / 6, 1, "{:.1f}", "pct")])
    a = pax(fig, w, h, 1.0, 1.55, 12.2, 4.4); clean(a, "y"); x = np.arange(5)
    for k, (v, col, lab) in enumerate([(s1, C["BLUE"], "First 9"), (s2, C["CORAL"], "Last 6"), (lg, C["MUTED"], "League average")]):
        a.bar(x + (k - 1) * 0.27, v.values, 0.25, color=col)
        for xi, vi in zip(x + (k - 1) * 0.27, v.values): a.text(xi, vi + 0.006, f"{vi*100:.0f}%", ha="center", fontsize=9.5, color=col, **B(9.5, col))
    a.set_xticks(x); a.set_xticklabels(LANES, fontsize=10.5, color=C["CREAM"]); a.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    legend_items(bg, 0.75, 1.0, [("First 9", C["BLUE"], "bar"), ("Last 6", C["CORAL"], "bar"), ("League average", C["MUTED"], "bar")])
    save(fig, "q4_entry_lanes")


def q4_lane_matrix():
    w, h = 14, 8.6
    pv = fe.groupby(["match_id", "lane5"]).size().unstack(fill_value=0).reindex(index=ORDER, columns=LANES).fillna(0)
    sh_ = pv.div(pv.sum(axis=1), axis=0)
    fig, bg = setup(w, h, "Q4 | routes, match by match", "Final-third entries by lane, every match",
                    "Share of each match's final-third entries per lane. Darker = more of the entries went that way. Number = entries.")
    a = pax(fig, w, h, 2.4, 1.5, 10.8, 4.8)
    cm = matplotlib.colors.LinearSegmentedColormap.from_list("m", [C["CANVAS"], C["CORAL"]])
    a.imshow(sh_.T.values, aspect="auto", cmap=cm, vmin=0, vmax=0.45)
    for i in range(5):
        for j in range(15):
            v = sh_.values[j, i]; a.text(j, i - 0.12, f"{v*100:.0f}%", ha="center", va="center", fontsize=9, color="white" if v > 0.3 else C["CREAM"], **B(9, "white" if v > 0.3 else C["CREAM"]))
            a.text(j, i + 0.22, f"{pv.values[j, i]:.0f}", ha="center", va="center", fontsize=7.5, color="white" if v > 0.3 else C["MUTED2"])
    a.axvline(8.5, color=C["CREAM"], lw=2.5)
    a.set_yticks(range(5)); a.set_yticklabels(LANES, fontsize=10, color=C["CREAM"]); a.set_xticks(range(15)); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"])
    for sp in a.spines.values(): sp.set_visible(False)
    a.tick_params(length=0)
    bg.text(0.75, 0.8, "Dark vertical line = split between the first 9 and the last 6.", fontsize=9.5, color=C["MUTED2"], va="center")
    save(fig, "q4_lane_matrix")


def q4_entropy_league():
    w, h = 13, 9.4
    rows = []
    for t in teams:
        d = E[E.team == t]
        if len(d) == 0: continue
        bx = BX[BX.team == t]
        rows.append((t, entropy(d.lane5.value_counts().reindex(LANES).fillna(0)), (d.lane5.isin([LANES[0], LANES[4]])).mean()))
    df = pd.DataFrame(rows, columns=["team", "ent", "wide"])
    v1 = entropy(fe[fe.per == "f"].lane5.value_counts().reindex(LANES).fillna(0)); v2 = entropy(fe[fe.per == "l"].lane5.value_counts().reindex(LANES).fillna(0))
    w1 = fe[fe.per == "f"].lane5.isin([LANES[0], LANES[4]]).mean(); w2 = fe[fe.per == "l"].lane5.isin([LANES[0], LANES[4]]).mean()
    fig, bg = setup(w, h, "Q4 | variety", "How varied were the routes into the final third?",
                    "Route variety = normalised Shannon entropy of final-third entries across five lanes (1 = perfectly spread). Against the share that went wide.")
    a = pax(fig, w, h, 1.2, 1.25, 11.0, 6.2); clean(a, "both")
    o = df[df.team != F]; a.scatter(o.wide, o.ent, s=90, color=C["MUTED"], alpha=0.8)
    for _, r in o.iterrows(): a.text(r.wide + 0.003, r.ent + 0.0015, sn(r.team), fontsize=8.5, color=C["MUTED2"])
    a.scatter(w1, v1, s=220, color=C["BLUE"], zorder=4); a.scatter(w2, v2, s=220, color=C["CORAL"], zorder=4)
    a.annotate("", xy=(w2, v2), xytext=(w1, v1), arrowprops=dict(arrowstyle="-|>", color=C["CREAM"], lw=1.8, mutation_scale=14))
    lbl(a, w1 + 0.004, v1 + 0.003, "Feyenoord, first 9", 10.5, C["BLUE"]); lbl(a, w2 + 0.004, v2 - 0.006, "Feyenoord, last 6", 10.5, C["CORAL"])
    a.set_xlabel("Share of entries through the wide lanes", color=C["MUTED2"], fontsize=10); a.set_ylabel("Route variety", color=C["MUTED2"], fontsize=10)
    a.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    save(fig, "q4_entropy_league")


def q4_side_share():
    w, h = 14, 8.4 + DH
    side = np.where(fe.end_y > 9.16, "L", np.where(fe.end_y < -9.16, "R", "C"))
    fe["side"] = side
    pv = fe.groupby(["match_id", "side"]).size().unstack(fill_value=0).reindex(ORDER).fillna(0); sh_ = pv.div(pv.sum(axis=1), axis=0)
    f1 = fe[fe.per == "f"].side.value_counts(normalize=True); f2 = fe[fe.per == "l"].side.value_counts(normalize=True)
    fig, bg = setup(w, h, "Q4 | flanks", "Left, centre or right: Feyenoord's entries per match",
                    "Share of final-third entries ending on the left (y above 9 m), through the centre strip, or on the right.")
    strip(bg, C, w, h, [("Left side", f1["L"], f2["L"], 0, "{:.0f}%", "pp"), ("Centre strip", f1["C"], f2["C"], 1, "{:.0f}%", "pp"), ("Right side", f1["R"], f2["R"], 0, "{:.0f}%", "pp")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.4); clean(a, "y"); x = np.arange(15)
    b = np.zeros(15)
    for sd, col, lab in [("L", C["BLUE"], "Left"), ("C", C["GOLD"], "Centre"), ("R", C["CORAL"], "Right")]:
        a.bar(x, sh_[sd], 0.7, bottom=b, color=col, edgecolor=C["CANVAS"], lw=1)
        for xi, bi, v in zip(x, b, sh_[sd]): a.text(xi, bi + v / 2, f"{v*100:.0f}", ha="center", va="center", fontsize=8.5, color="white", **B(8.5, "white"))
        b += sh_[sd].values
    a.axvline(8.5, color=C["CREAM"], lw=2.5); a.set_ylim(0, 1); a.set_xlim(-0.5, 14.5)
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    legend_items(bg, 0.75, 0.98, [("Left", C["BLUE"], "bar"), ("Centre", C["GOLD"], "bar"), ("Right", C["CORAL"], "bar")], step=1.6)
    save(fig, "q4_side_share")


def atype(d):
    aa = d.assist_action.fillna("NONE")
    return np.select([d.set_piece == 1, aa.isin(["HIGH_CROSS", "LOW_CROSS"]), aa.isin(["LOW_PASS", "DIAGONAL_PASS", "SHORT_AERIAL_PASS"]), aa.isin(["CHIPPED_PASS"]), aa == "HEADER", aa == "NONE"],
                     ["Set piece", "Cross", "Ground pass", "Chipped pass", "Header knock-on", "Individual / rebound"], "Other")


def q4_creation_mix():
    w, h = 14, 8.6 + DH
    s["kind"] = atype(s); sh["kind"] = atype(sh)
    K = ["Ground pass", "Cross", "Chipped pass", "Header knock-on", "Individual / rebound", "Set piece", "Other"]
    KC = [C["TEAL"], C["CORAL"], C["GOLD"], C["PURPLE"], C["BLUE"], C["MUTED"], "#C9D3D8"]
    f1 = s[s.per == "f"].groupby("kind").m1.sum().reindex(K).fillna(0); f2 = s[s.per == "l"].groupby("kind").m1.sum().reindex(K).fillna(0)
    n1 = s[s.per == "f"].kind.value_counts().reindex(K).fillna(0); n2 = s[s.per == "l"].kind.value_counts().reindex(K).fillna(0)
    lg = sh.groupby("kind").m1.sum().reindex(K).fillna(0)
    fig, bg = setup(w, h, "Q4 | how chances were made", "What came before each Feyenoord shot",
                    "Shot xG by the action that set the shot up. Individual / rebound = no assisting pass (dribble, loose ball, rebound).")
    strip(bg, C, w, h, [("Shots from crosses", n1["Cross"] / n1.sum(), n2["Cross"] / n2.sum(), -1, "{:.0f}%", "pp"),
                        ("xG from ground passes", f1["Ground pass"] / 9, f2["Ground pass"] / 6, 1, "{:.2f}", "pct"),
                        ("xG from crosses", f1["Cross"] / 9, f2["Cross"] / 6, 1, "{:.2f}", "pct"),
                        ("xG from set pieces", f1["Set piece"] / 9, f2["Set piece"] / 6, 1, "{:.2f}", "pct")])
    a = pax(fig, w, h, 1.8, 1.45, 11.6, h - 5.4); a.axis("off"); a.set_xlim(0, 1); a.set_ylim(-0.6, 2.5)
    for yi, (v, lab, col) in enumerate([(lg, "LEAGUE", C["MUTED2"]), (f2, "LAST 6", C["CORAL"]), (f1, "FIRST 9", C["BLUE"])]):
        q = v / v.sum(); x0 = 0
        for kk, kc in zip(K, KC):
            a.barh(yi, q[kk], 0.62, left=x0, color=kc, edgecolor=C["CANVAS"], lw=1.5)
            if q[kk] > 0.05: a.text(x0 + q[kk] / 2, yi, f"{q[kk]*100:.0f}%", ha="center", va="center", fontsize=9.5, color="white", **B(9.5, "white"))
            x0 += q[kk]
        a.text(-0.012, yi, lab, ha="right", va="center", fontsize=11, color=col, **B(11, col))
    for i, (kk, kc) in enumerate(zip(K, KC)):
        bg.add_patch(Rectangle((0.75 + i * 1.85, 0.92), 0.22, 0.16, color=kc)); bg.text(1.09 + i * 1.85, 1.0, kk, fontsize=9, color=C["CREAM"], va="center")
    save(fig, "q4_creation_mix")


def q4_tempo():
    w, h = 14, 8.4 + DH
    bins = [0, 10, 20, 40, 400]; labs = ["Under 10 s", "10 to 20 s", "20 to 40 s", "Over 40 s"]
    op = s[s.set_piece == 0]; lo = sh[sh.set_piece == 0]
    g = lambda d, n: d.groupby(pd.cut(d.poss_t, bins, labels=labs)).m1.sum() / n
    f1, f2 = g(op[op.per == "f"], 9), g(op[op.per == "l"], 6); lg = g(lo, 268)
    fig, bg = setup(w, h, "Q4 | tempo", "How long Feyenoord had the ball before their shots",
                    "Open-play shot xG per match by the length of the possession it came from. Short possessions = fast attacks and counters.")
    strip(bg, C, w, h, [(f"xG, {l.lower()}" if i else "xG, under 10 s", f1[l], f2[l], 1, "{:.2f}", "pct") for i, l in enumerate(labs)])
    a = pax(fig, w, h, 1.0, 1.55, 12.2, 4.3); clean(a, "y"); x = np.arange(4)
    for k, (v, col) in enumerate([(f1, C["BLUE"]), (f2, C["CORAL"]), (lg, C["MUTED"])]):
        a.bar(x + (k - 1) * 0.27, v.values, 0.25, color=col)
        for xi, vi in zip(x + (k - 1) * 0.27, v.values): a.text(xi, vi + 0.01, f"{vi:.2f}", ha="center", fontsize=9.5, color=col, **B(9.5, col))
    a.set_xticks(x); a.set_xticklabels(labs, fontsize=10.5, color=C["CREAM"]); a.set_ylabel("Open-play shot xG per match", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 1.0, [("First 9", C["BLUE"], "bar"), ("Last 6", C["CORAL"], "bar"), ("League average", C["MUTED"], "bar")])
    save(fig, "q4_tempo")


def q4_shot_origin():
    w, h = 14, 9.4 + DH
    op = s[s.set_piece == 0]
    fig, bg = setup(w, h, "Q4 | where attacks began", "Where Feyenoord's shot possessions started",
                    "Start of the possession for every open-play shot, on a full pitch attacking right. Size = shot xG. Vertical spread is random, for readability.")
    hi = lambda d: (d.poss_start_x > 17.5).mean(); own = lambda d: (d.poss_start_x < 0).mean()
    d1, d2 = op[op.per == "f"], op[op.per == "l"]
    strip(bg, C, w, h, [("Shots from final-third regains", hi(d1), hi(d2), 1, "{:.0f}%", "pp"), ("Shots from own-half starts", own(d1), own(d2), 0, "{:.0f}%", "pp"),
                        ("Average start (m from halfway)", d1.poss_start_x.mean(), d2.poss_start_x.mean(), 1, "{:+.1f}", "abs1")])
    for j, (d, col, lab) in enumerate([(d1, C["BLUE"], "FIRST 9"), (d2, C["CORAL"], "LAST 6")]):
        a = pax(fig, w, h, 0.7 + j * 6.4, 1.25, 6.2, h - 5.2); pitch(a)
        a.scatter(d.poss_start_x, np.zeros(len(d)) + np.random.default_rng(1).uniform(-30, 30, len(d)), s=30 + d.m1 * 500, color=col, alpha=0.55, edgecolor="white", lw=0.5)
        a.axvline(17.5, color=C["MUTED"], lw=1, ls="--")
        bg.text(0.7 + j * 6.4 + 3.1, 1.0, f"{lab}  |  {len(d)} open-play shots  |  {hi(d)*100:.0f}% from final-third regains", ha="center", fontsize=9.5, color=col, **B(9.5, col))
    save(fig, "q4_shot_origin")


def q4_box_entries():
    w, h = 14, 9.2 + DH
    fig, bg = setup(w, h, "Q4 | into the box", "Where Feyenoord's box entries came from",
                    "Start location of every completed pass or carry into the penalty area. Coral lines = crosses from wide.")
    n = lambda per, cond=None: (len(fb[fb.per == per]) if cond is None else cond(fb[fb.per == per]).sum()) / N[per]
    N = {"f": 9, "l": 6}
    strip(bg, C, w, h, [("Box entries per match", n("f"), n("l"), 1, "{:.1f}", "pct"), ("From the wide lanes", n("f", lambda d: d.lane5.str.contains("wide")), n("l", lambda d: d.lane5.str.contains("wide")), 0, "{:.1f}", "pct"),
                        ("From centre and half-spaces", n("f", lambda d: ~d.lane5.str.contains("wide")), n("l", lambda d: ~d.lane5.str.contains("wide")), 1, "{:.1f}", "pct")])
    for j, (per, col, lab) in enumerate([("f", C["BLUE"], "FIRST 9"), ("l", C["CORAL"], "LAST 6")]):
        a = pax(fig, w, h, 0.75 + j * 6.4, 1.3, 6.1, h - 5.2); vpitch(a, ymin=8); a.set_adjustable("datalim")
        d = fb[fb.per == per]; wide = d.lane5.str.contains("wide")
        clip = Rectangle((-34, 0), 68, 52.5, transform=a.transData)
        for _, r in d.iterrows():
            ln, = a.plot([-r.y, -r.end_y], [r.x, r.end_x], color=C["CORAL"] if "wide" in r.lane5 else C["BLUE"], lw=0.9, alpha=0.55, zorder=2); ln.set_clip_path(clip)
        a.scatter(-d.y, d.x, s=10, color=np.where(wide, C["CORAL"], C["BLUE"]), zorder=3)
        bg.text(0.75 + j * 6.4 + 3.05, 0.95, f"{lab}  |  {len(d)} box entries  |  {wide.mean()*100:.0f}% from the wide lanes", ha="center", fontsize=9.5, color=col, **B(9.5, col))
    save(fig, "q4_box_entries")


def q4_pass_direction():
    w, h = 14, 8.4 + DH
    q = Q.set_index(["match_id", "squad_id"]); fq = q.xs(FID, level=1).reindex(ORDER)
    fq["back_share"] = fq.f3_back / (fq.f3_fwd + fq.f3_back)
    lgq = Q.f3_back.sum() / (Q.f3_fwd.sum() + Q.f3_back.sum())
    i1, i2 = fq.iloc[:9], fq.iloc[9:]
    fig, bg = setup(w, h, "Q4 | circulation", "Forward or back in the final third",
                    "Share of Feyenoord's final-third passes played forward and backward per match. A high backward share = recycling around a set block.")
    strip(bg, C, w, h, [("Final-third passes", i1.f3_passes.mean(), i2.f3_passes.mean(), 0, "{:.0f}", "pct"), ("Forward share", i1.f3_fwd.mean(), i2.f3_fwd.mean(), 1, "{:.0f}%", "pp"),
                        ("Backward share", i1.f3_back.mean(), i2.f3_back.mean(), -1, "{:.0f}%", "pp"), ("Backward per forward", (i1.f3_back / i1.f3_fwd).mean(), (i2.f3_back / i2.f3_fwd).mean(), -1, "{:.2f}", "pct")])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.4); clean(a, "y"); shade_last6(a); x = np.arange(15)
    a.bar(x - 0.18, fq.f3_fwd, 0.34, color=C["TEAL"]); a.bar(x + 0.18, fq.f3_back, 0.34, color=C["MUTED"])
    a.axhline(Q.f3_fwd.mean(), color=C["TEAL"], lw=1.2, ls=":"); a.axhline(Q.f3_back.mean(), color=C["MUTED2"], lw=1.2, ls=":")
    for xi, v in zip(x, fq.f3_fwd): a.text(xi - 0.18, v + 0.005, f"{v*100:.0f}", ha="center", fontsize=8, color=C["TEAL"])
    for xi, v in zip(x, fq.f3_back): a.text(xi + 0.18, v + 0.005, f"{v*100:.0f}", ha="center", fontsize=8, color=C["MUTED2"])
    a.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5); a.set_ylabel("Share of final-third passes", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 0.98, [("Forward", C["TEAL"], "bar"), ("Backward", C["MUTED"], "bar")], step=2.0)
    bg.text(5.0, 0.98, "Dotted lines = league averages", fontsize=9.5, color=C["MUTED2"], va="center")
    save(fig, "q4_pass_direction")


def q4_cross_league():
    w, h = 13, 9.4
    pp = p[(p.op == 1) if "op" in p else True]
    rows = []
    for t in teams:
        tp = p[(p.team == t) & p.is_cross]; tb = BX[BX.team == t]
        if len(tb) == 0: continue
        rows.append((t, len(tp) / max(1, tb.match_id.nunique()), tp.completed.mean(), len(tb) / tb.match_id.nunique()))
    df = pd.DataFrame(rows, columns=["team", "cr", "cmp", "bx"])
    fp = p[(p.squad_id == FID) & p.is_cross].copy(); fp["per"] = fp.match_id.map(per_)
    pts = [(len(fp[fp.per == per]) / N, fp[fp.per == per].completed.mean(), col, lab) for per, N, col, lab in [("f", 9, C["BLUE"], "Feyenoord, first 9"), ("l", 6, C["CORAL"], "Feyenoord, last 6")]]
    fig, bg = setup(w, h, "Q4 | crossing", "Crossing volume and accuracy across the league",
                    "Crosses per match against the share that found a team-mate. Bottom right = crossing a lot without much success.")
    a = pax(fig, w, h, 1.2, 1.25, 11.0, 6.2); clean(a, "both")
    o = df[df.team != F]; a.scatter(o.cr, o.cmp, s=90, color=C["MUTED"], alpha=0.8)
    for _, r in o.iterrows(): a.text(r.cr + 0.15, r.cmp + 0.002, sn(r.team), fontsize=8.5, color=C["MUTED2"])
    for x_, y_, col, lab in pts:
        a.scatter(x_, y_, s=220, color=col, zorder=4); lbl(a, x_ + 0.25, y_ + 0.004, lab, 10.5, col)
    a.annotate("", xy=pts[1][:2], xytext=pts[0][:2], arrowprops=dict(arrowstyle="-|>", color=C["CREAM"], lw=1.8, mutation_scale=14))
    a.set_xlabel("Crosses per match", color=C["MUTED2"], fontsize=10); a.set_ylabel("Cross completion", color=C["MUTED2"], fontsize=10)
    a.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    save(fig, "q4_cross_league")


def q4_dribbles():
    w, h = 14, 8.4 + DH
    q = Q.set_index(["match_id", "squad_id"]); fq = q.xs(FID, level=1).reindex(ORDER)
    fd = mv[(mv.squad_id == FID) & (mv.action_type == "DRIBBLE") & (mv.x > 17.5)].copy(); fd["per"] = fd.match_id.map(per_)
    xd = fd.groupby("match_id").xd_added.sum().reindex(ORDER).fillna(0)
    who = fd.groupby(["player_name", "per"]).size().unstack(fill_value=0)
    fig, bg = setup(w, h, "Q4 | taking players on", "Feyenoord's carries and dribbles in the final third",
                    "Carries and dribbles that started in the final third per match (bars), and the xDanger they added (line).")
    top = who.sum(axis=1).sort_values().index[-2:][::-1]
    strip(bg, C, w, h, [("Final-third carries", fq.f3_dribbles.iloc[:9].mean(), fq.f3_dribbles.iloc[9:].mean(), 1, "{:.0f}", "pct"), ("xDanger added from them", xd.iloc[:9].mean(), xd.iloc[9:].mean(), 1, "{:.2f}", "abs")]
          + [(f"{n.split()[-1] if 'Moussa' not in n else 'Hadj Moussa'} per match", who.loc[n, "f"] / 9, who.loc[n, "l"] / 6, 0, "{:.1f}", "pct") for n in top])
    a = pax(fig, w, h, 1.1, 1.75, 12.2, 4.4); clean(a, "y"); shade_last6(a); x = np.arange(15)
    a.bar(x, fq.f3_dribbles, 0.6, color=[C["BLUE"]] * 9 + [C["CORAL"]] * 6, alpha=0.85)
    a2 = a.twinx(); a2.plot(x, xd, color=C["CREAM"], lw=2.2, marker="o", ms=5); a2.tick_params(length=0, colors=C["MUTED2"], labelsize=9)
    for sp in a2.spines.values(): sp.set_visible(False)
    a.set_xticks(x); a.set_xticklabels(match_labels(), fontsize=8.5, color=C["CREAM"]); a.set_xlim(-0.5, 14.5); a.set_ylabel("Final-third carries", color=C["MUTED2"], fontsize=10)
    legend_items(bg, 0.75, 0.98, [("Carries and dribbles", C["BLUE"], "bar"), ("xDanger added (right axis)", C["CREAM"], "line")], step=2.9)
    save(fig, "q4_dribbles")


if __name__ == "__main__":
    for fn in (q4_entry_lanes, q4_lane_matrix, q4_entropy_league, q4_side_share, q4_creation_mix, q4_tempo, q4_shot_origin, q4_box_entries, q4_pass_direction, q4_cross_league, q4_dribbles):
        if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]: fn()
