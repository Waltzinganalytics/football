"""xPrevention 1.2 on IMPECT, step 5: do Opta and IMPECT tell the same story? Same matches, 2024/25 and 2025/26.
Output: data/compare_opta.csv (one row per keeper and season), data/compare_report.json"""
import json
import re
import unicodedata
import numpy as np
import pandas as pd
from pathlib import Path

D = Path(__file__).resolve().parent / "data"
O = D.parents[1] / "data"
FAM = ["pae", "pae_crosses", "pae_set_pieces", "pae_deep", "pae_loose"]
norm = lambda s: re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", s.replace("ø", "o").replace("đ", "d")).encode("ascii", "ignore").decode().lower())
SUF = {"jr", "jr."}


def key(n):
    p = [w for w in n.split() if w.lower() not in SUF]
    return p[0][0].lower(), n


def load(folder, opta):
    g = pd.read_parquet(folder / "gk_match.parquet")
    g = g[g.season.isin(["2024-2025", "2025-2026"]) & (g.minutes > 0)].copy()
    # Opta splits forward balls into through balls and other deep forward balls, IMPECT has no through-ball tag
    g["pae_deep"] = g.pae_deep_forward_balls + (g.pae_through_balls if opta else 0)
    g["pae_loose"] = g.pae_ground_and_loose
    return g


o, i = load(O, True), load(D, False)
o["date"] = o.match_id.str[:10]
i["date"] = i.match_id.map(pd.read_parquet(D / "events.parquet", columns=["match_id", "date"]).drop_duplicates().set_index("match_id").date)
# same keeper: same date, same first initial, surname of one contained in the full name of the other
a = o[["season", "date", "player_id", "name"]].merge(i[["season", "date", "player_id", "name"]], on=["season", "date"], suffixes=("_o", "_i"))
last = lambda n: norm([w for w in n.split(" ", 1)[1:] or [n]][0].replace(" Jr.", ""))
a["ok"] = [x[0].lower() == norm(y)[0] and last(x) in norm(y) for x, y in zip(a.name_o, a.name_i)]
ids = a[a.ok].groupby(["player_id_o", "player_id_i"]).agg(n=("ok", "size"), name=("name_i", "last")).reset_index()
assert ids.player_id_o.is_unique and ids.player_id_i.is_unique, ids[ids.duplicated("player_id_o", False) | ids.duplicated("player_id_i", False)]
print("keepers linked", len(ids), "| Opta", o.player_id.nunique(), "| IMPECT", i.player_id.nunique())
print("not linked, Opta:", sorted(set(o[~o.player_id.isin(ids.player_id_o)].name)), "IMPECT:", sorted(set(i[~i.player_id.isin(ids.player_id_i)].name)))
o, i = o.merge(ids, left_on="player_id", right_on="player_id_o", suffixes=("_x", "")), i.merge(ids, left_on="player_id", right_on="player_id_i", suffixes=("_x", ""))
m = o.merge(i, on=["season", "date", "player_id_o"], suffixes=("_opta", "_impect"))
print("keeper-matches in both", len(m), "of", len(o), len(i))
SUM = FAM + ["taken", "exp_taken", "prevented", "minutes"]


def per90(x):
    s = x.groupby(["season", "player_id_o"]).agg({f"{c}_{p}": "sum" for c in SUM for p in ("opta", "impect")} | {"name_opta": "last"})
    for p in ("opta", "impect"):
        for c in FAM + ["taken", "prevented"]:
            s[f"{c}_{p}"] = s[f"{c}_{p}"] / s[f"minutes_{p}"] * 90
    return s


t = per90(m)
q = t[t.minutes_opta >= 900]
m = m.sort_values(["player_id_o", "season", "date"])
half = m.groupby(["player_id_o", "season"]).cumcount() % 2
h = [per90(m[half == k]) for k in (0, 1)]
h = h[0].join(h[1], lsuffix="_a", rsuffix="_b", how="inner")
h = h[(h.minutes_opta_a >= 450) & (h.minutes_opta_b >= 450)]
rng = np.random.default_rng(20261222)
r = lambda a, b: float(np.corrcoef(a, b)[0, 1])


def ci(a, b):
    a, b = np.asarray(a), np.asarray(b)
    j = rng.integers(0, len(a), (2000, len(a)))
    return [round(float(v), 2) for v in np.percentile([r(a[k], b[k]) for k in j], [2.5, 97.5])]


rep = {"keeper_seasons": len(q), "split_half_n": len(h), "same_matches": {}, "split_half": {}}
for c in FAM + ["taken", "prevented"]:
    rep["same_matches"][c] = [round(r(q[f"{c}_opta"], q[f"{c}_impect"]), 2), ci(q[f"{c}_opta"], q[f"{c}_impect"])]
    f = lambda p1, p2: (r(h[f"{c}_{p1}_a"], h[f"{c}_{p2}_b"]) + r(h[f"{c}_{p1}_b"], h[f"{c}_{p2}_a"])) / 2
    rep["split_half"][c] = {"opta": round(f("opta", "opta"), 2), "impect": round(f("impect", "impect"), 2), "opta_to_impect": round(f("opta", "impect"), 2)}
q = q.assign(rank_opta=q.groupby("season").pae_opta.rank(ascending=False), rank_impect=q.groupby("season").pae_impect.rank(ascending=False))
q.reset_index().to_csv(D / "compare_opta.csv", index=False)
rep["both_above_or_below"] = round(float((np.sign(q.pae_opta) == np.sign(q.pae_impect)).mean()), 2)
json.dump(rep, open(D / "compare_report.json", "w"), indent=1)
print(json.dumps(rep, indent=1))
print(q.reset_index().sort_values(["season", "rank_opta"])[["season", "name_opta", "minutes_opta", "minutes_impect", "pae_opta", "pae_impect", "rank_opta", "rank_impect", "taken_opta", "taken_impect"]].round(2).to_string(index=False))
