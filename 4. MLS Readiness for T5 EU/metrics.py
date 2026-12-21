"""MLS vs Top 5: intensity, defensive commitment and awareness from Opta team-match events.
Source: League Drift Opta cache (60 random matches per league-season, built from raw Opta JSON)."""
import glob, os, re, unicodedata
import numpy as np, pandas as pd

CACHE = os.path.expanduser("~/Event data/IMPECT/League Drift/Opta/cache")
LEAGUES = {"USA - MLS": "MLS", "England - Premier League": "Premier League", "Spain - Primera División": "LaLiga",
           "Italy - Serie A": "Serie A", "Germany - Bundesliga": "Bundesliga", "France - Ligue 1": "Ligue 1"}
T5 = ["Premier League", "LaLiga", "Serie A", "Bundesliga", "Ligue 1"]

# metric: (label, group, higher_is_better, numerator fn, denominator fn) -> ratio of sums per unit
METRICS = [
    ("ppda", "PPDA (opp. passes per def. action)", "Intensity", False),
    ("high_regain", "High regains per match", "Intensity", True),
    ("press_vol", "Tackles + interceptions per 100 opp. passes", "Intensity", True),
    ("duel_vol", "Aerial duels per match", "Commitment", True),
    ("entry_rate", "Opp. final-third entries per 100 opp. passes", "Commitment", False),
    ("box_conc", "Box shots conceded per 10 opp. final-third entries", "Commitment", False),
    ("int_share", "Interceptions as % of tackles + interceptions", "Awareness", True),
    ("recov_rate", "Ball recoveries per 100 opp. passes", "Awareness", True),
    ("foul_rate", "Fouls per 10 tackles + interceptions", "Awareness", False),
]


def team_names(d):
    """Map Opta contestant ids to club names: intersect the 'Home - Away' names in each team's file names."""
    out = {}
    for t, g in d.groupby("team"):
        sets = [set(re.sub(r"^\d{4}-\d{2}-\d{2}_|\.json$", "", f).split(" - ")) for f in g.file.unique()]
        common = set.intersection(*sets) if sets else set()
        out[t] = sorted(common)[0] if len(common) == 1 else (sorted(common)[0] if common else t[:8])
    return out


def load():
    rows = []
    for f in glob.glob(f"{CACHE}/*.parquet"):
        for k, lab in LEAGUES.items():
            m = re.match(re.escape(k) + r" (\d{4}(?:-\d{4})?)\.parquet$", unicodedata.normalize("NFC", os.path.basename(f)))
            if m:
                d = pd.read_parquet(f); d["lg"] = lab; d["season"] = m.group(1); rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    # opponent columns
    o = d[["file", "team", "passes", "final3", "box_shots"]].rename(
        columns={"team": "opp", "passes": "opp_passes", "final3": "opp_final3", "box_shots": "opp_box_shots"})
    d = d.merge(o, on=["file", "opp"], how="left")
    d["file"] = d.file.map(lambda f: unicodedata.normalize("NFC", f))
    d["name"] = d.team.map(team_names(d))
    d["syear"] = d.season.str[:4].astype(int)
    return d


def parts(d):
    """Numerator and denominator per team-match for every metric (league value = sum num / sum den)."""
    ti = d.tackles + d.ints
    return {
        "ppda": (d.opp_pass_zone, d.def_zone),
        "high_regain": (d.high_regain, pd.Series(1, index=d.index)),
        "press_vol": (100 * ti, d.opp_passes),
        "duel_vol": (d.aerials, pd.Series(1, index=d.index)),
        "entry_rate": (100 * d.opp_final3, d.opp_passes),
        "box_conc": (10 * d.opp_box_shots, d.opp_final3),
        "int_share": (100 * d.ints, ti),
        "recov_rate": (100 * d.recov, d.opp_passes),
        "foul_rate": (10 * d.fouls, ti),
    }
