"""Player-level MLS vs Top 5: off-ball intensity, commitment, awareness by position.
SkillCorner physical (out-of-possession running, defending phases) + IMPECT (presses, duels, ball wins)."""
import numpy as np, pandas as pd, unicodedata, re
T5 = ["Premier League", "LaLiga", "Serie A", "Bundesliga", "Ligue 1"]
POS = ["Central Defender", "Full Back", "Midfield", "Wide Attacker", "Center Forward"]
IMP_POS = {"CENTRAL_DEFENDER": "Central Defender", "LEFT_WINGBACK_DEFENDER": "Full Back", "RIGHT_WINGBACK_DEFENDER": "Full Back",
           "DEFENSE_MIDFIELD": "Midfield", "CENTRAL_MIDFIELD": "Midfield", "ATTACKING_MIDFIELD": "Midfield",
           "LEFT_WINGER": "Wide Attacker", "RIGHT_WINGER": "Wide Attacker", "CENTER_FORWARD": "Center Forward"}
MIN_MIN = 600
rng = np.random.default_rng(11)

# metric key: (label, pillar, source, higher_is_better, unit)
M = {
 "hi_otip":   ("High-intensity distance out of possession", "Intensity", "SC", True, "m / 30 min OTIP"),
 "spr_otip":  ("Sprints out of possession", "Intensity", "SC", True, "per 30 min OTIP"),
 "acc_otip":  ("High accelerations out of possession", "Intensity", "SC", True, "per 30 min OTIP"),
 "presses":   ("Presses", "Intensity", "IM", True, "per 90"),
 "press_bu":  ("Presses on opponent build-up", "Intensity", "IM", True, "per 90"),
 "hi_trans":  ("HI distance in defensive transition", "Commitment", "SC", True, "m / 5 min phase"),
 "spr_trans": ("Sprints in defensive transition", "Commitment", "SC", True, "per 5 min phase"),
 "hi_low":    ("HI distance in a low block", "Commitment", "SC", True, "m / 5 min phase"),
 "gduels":    ("Defensive ground duels", "Commitment", "IM", True, "per 90"),
 "gduel_win": ("Defensive ground duels won", "Commitment", "IM", True, "%"),
 "aduels":    ("Defensive aerial duels", "Commitment", "IM", True, "per 90"),
 "cpress":    ("Counter-presses after own loss", "Awareness", "IM", True, "per 90"),
 "win_trans": ("Ball wins in defensive transition", "Awareness", "IM", True, "per 90"),
 "int_share": ("Interceptions as % of ball wins", "Awareness", "IM", True, "%"),
 "sec_ball":  ("Second balls won", "Awareness", "IM", True, "per 90"),
 "foul_duel": ("Fouls per defensive duel", "Awareness", "IM", False, "ratio"),
}


def nfc(s): return unicodedata.normalize("NFC", str(s))


def load_sc():
    a = pd.read_parquet("skillcorner/physical_poss.parquet"); b = pd.read_parquet("skillcorner/physical_phase.parquet")
    key = ["player_id", "team_id", "season_id", "position_group"]
    b = b[key + [c for c in b.columns if c.endswith("_p5phase") or c.startswith("minutes_full_otip_")]]
    d = a.merge(b, on=key, how="left")
    d["tot_min"] = d.minutes_full_all * d.count_match
    d = d[(d.tot_min >= MIN_MIN) & d.position_group.isin(POS)].copy()
    d["hi_otip"] = d.hi_distance_full_otip_p30otip
    d["spr_otip"] = d.sprint_count_full_otip_p30otip
    d["acc_otip"] = d.highaccel_count_full_otip_p30otip
    d["hi_trans"] = d.hi_distance_full_otip_defendingtransition_p5phase
    d["spr_trans"] = d.sprint_count_full_otip_defendingtransition_p5phase
    d["hi_low"] = d.hi_distance_full_otip_lowblock_p5phase
    d["otip_share"] = d.minutes_full_otip / d.minutes_full_all
    d["name"] = d.player_name.map(nfc); d["team"] = d.team_name.map(nfc); d["pos"] = d.position_group
    d["birth"] = d.player_birthdate.astype(str).str[:10]; d["season"] = d.ss
    return d


def load_im():
    out = []
    for lg in ["MLS"] + T5:
        d = pd.read_parquet(f"impect/{lg}.parquet"); d["lg"] = lg
        d["season"] = "2026" if lg == "MLS" else "2026/27"
        out.append(d)
    d = pd.concat(out, ignore_index=True)
    d["pos"] = d.position.map(IMP_POS)
    d = d[d.pos.notna() & (d.playDuration >= MIN_MIN * 60)].copy()
    g = lambda c: d[c].fillna(0) if c in d else 0
    d["presses"] = g("NUMBER_OF_PRESSES"); d["press_bu"] = g("NUMBER_OF_PRESSES_BUILD_UP")
    duels = g("WON_GROUND_DUELS_DEF") + g("LOST_GROUND_DUELS_DEF")
    d["gduels"] = duels; d["gduel_win"] = np.where(duels > 0, 100 * g("WON_GROUND_DUELS_DEF") / duels.replace(0, np.nan), np.nan)
    d["aduels"] = g("WON_AERIAL_DUELS_DEF") + g("LOST_AERIAL_DUELS_DEF")
    d["cpress"] = g("NUMBER_OF_PRESSES_COUNTER_PRESS")
    d["win_trans"] = g("BALL_WIN_NUMBER_AT_PHASE_DEFENSIVE_TRANSITION")
    bw = g("BALL_WIN_NUMBER"); d["int_share"] = np.where(bw > 0, 100 * g("BALL_WIN_NUMBER_BY_ACTION_INTERCEPTION") / bw.replace(0, np.nan), np.nan)
    d["sec_ball"] = g("SECOND_BALL_WIN")
    d["foul_duel"] = np.where(duels > 0, g("NUMBER_OF_FOULS") / duels.replace(0, np.nan), np.nan)
    d["name"] = d.commonname.fillna(d.firstname.fillna("") + " " + d.lastname.fillna("")).map(nfc)
    d["team"] = d.squadName.map(nfc); d["birth"] = d.birthdate.astype(str).str[:10]
    d["tot_min"] = d.playDuration / 60
    return d


def gaps(sc, im):
    rows = []
    for k, (lab, pil, src, hib, unit) in M.items():
        d = sc if src == "SC" else im
        for pos in POS:
            x = d[(d.pos == pos) & d[k].notna()]
            m = x[x.lg == "MLS"][k].values; t = x[x.lg.isin(T5)]
            # T5 median: equal weight per league = median of pooled players weighted so each league counts the same
            tv = t[k].values; w = 1 / t.groupby("lg")[k].transform("size").values
            def wmed(v, w):
                o = np.argsort(v); c = np.cumsum(w[o]); return v[o][np.searchsorted(c, c[-1] / 2)]
            def wq(v, w, q):
                o = np.argsort(v); c = np.cumsum(w[o]); return v[o][np.searchsorted(c, c[-1] * q)]
            t5med = wmed(tv, w); mmed = np.median(m)
            bar = wq(tv, w, .25 if hib else .75)
            bs = []
            for _ in range(800):
                mi = rng.integers(0, len(m), len(m)); ti = rng.integers(0, len(tv), len(tv))
                bs.append(np.median(m[mi]) - wmed(tv[ti], w[ti]))
            bs = np.array(bs); p = max(2 * min((bs > 0).mean(), (bs < 0).mean()), 1 / 800)
            sd = np.sqrt(np.cov(tv, aweights=w))
            lgmed = t.groupby("lg")[k].median()
            sgn = 1 if hib else -1
            rows.append(dict(metric=k, label=lab, pillar=pil, source=src, higher_better=hib, unit=unit, pos=pos,
                             n_mls=len(m), n_t5=len(tv), mls_med=mmed, t5_med=t5med, t5_bar=bar,
                             gap_pct=sgn * 100 * (mmed / t5med - 1), gap_sd=sgn * (mmed - t5med) / sd,
                             lo=sgn * np.quantile(bs, .05 if hib else .95) / sd, hi=sgn * np.quantile(bs, .95 if hib else .05) / sd, p=p,
                             mls_clear=100 * ((m >= bar) if hib else (m <= bar)).mean(),
                             t5_lg_min=(lgmed.min() if hib else lgmed.max()), t5_lg_max=(lgmed.max() if hib else lgmed.min()),
                             t5_floor_lg=(lgmed.idxmin() if hib else lgmed.idxmax())))
    return pd.DataFrame(rows)


def pctile(df, k, pos, hib, pool):
    v = pool[(pool.pos == pos)][k].dropna().values
    x = df[k].values
    r = np.array([np.mean(v < xi) + 0.5 * np.mean(v == xi) if not np.isnan(xi) else np.nan for xi in x]) * 100
    return r if hib else 100 - r


def readiness(sc, im):
    """MLS 2026 players: percentile vs Top 5 players at the same position, per pillar, SC and IMPECT linked by birthdate + surname."""
    out = []
    for src, d in (("SC", sc), ("IM", im)):
        mls = d[(d.lg == "MLS") & (d.season == "2026")].copy()
        pool = d[d.lg.isin(T5)]
        for pos in POS:
            sub = mls[mls.pos == pos].copy()
            for k, (lab, pil, s, hib, u) in M.items():
                if s != src: continue
                sub["pc_" + k] = pctile(sub, k, pos, hib, pool)
                bar = pool[pool.pos == pos][k].quantile(.25 if hib else .75)
                sub["clr_" + k] = (sub[k] >= bar) if hib else (sub[k] <= bar)
            sub["src"] = src; out.append(sub)
    R = pd.concat(out, ignore_index=True)
    R["sur"] = R.name.map(lambda n: re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower().split()[-1]) if n.strip() else "")
    cols_sc = [c for c in R.columns if (c.startswith("pc_") or c.startswith("clr_")) and M[c.split("_", 1)[1]][2] == "SC"]
    cols_im = [c for c in R.columns if (c.startswith("pc_") or c.startswith("clr_")) and M[c.split("_", 1)[1]][2] == "IM"]
    S = R[R.src == "SC"].sort_values("tot_min", ascending=False).drop_duplicates(["birth", "sur"])[["name", "team", "pos", "birth", "sur", "tot_min"] + cols_sc]
    I = R[R.src == "IM"].sort_values("tot_min", ascending=False).drop_duplicates(["birth", "sur"])[["birth", "sur", "name", "team", "pos", "tot_min"] + cols_im].rename(columns={"pos": "pos_im", "tot_min": "min_im", "name": "name_im", "team": "team_im"})
    J = S.merge(I, on=["birth", "sur"], how="inner")
    J = J[(J.tot_min >= 900) & (J.min_im >= 900)]
    for pil in ["Intensity", "Commitment", "Awareness"]:
        J["pil_" + pil] = J[[f"pc_{k}" for k, v in M.items() if v[1] == pil]].mean(axis=1, skipna=True)
    J["ready"] = J[["pil_Intensity", "pil_Commitment", "pil_Awareness"]].mean(axis=1)
    J["bars_cleared"] = J[[f"clr_{k}" for k in M]].sum(axis=1)
    return J


if __name__ == "__main__":
    sc, im = load_sc(), load_im()
    G = gaps(sc, im); G.to_csv("position_gaps.csv", index=False)
    J = readiness(sc, im); J.to_csv("mls_2026_t5_readiness.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    print(G.pivot(index="metric", columns="pos", values="gap_sd").reindex(list(M)).round(2))
    print(G.pivot(index="metric", columns="pos", values="p").reindex(list(M)).round(3))
    print("n", G.groupby("pos")[["n_mls", "n_t5"]].min())
    # context: OTIP share per league
    print(sc.groupby("lg").apply(lambda g: np.average(g.otip_share, weights=g.tot_min)).round(3))
    print(len(J), "linked MLS 2026 players")
    print(J.sort_values("ready", ascending=False).groupby("pos").head(3)[["name", "team", "pos", "ready", "bars_cleared", "pil_Intensity", "pil_Commitment", "pil_Awareness"]].round(1).to_string())
