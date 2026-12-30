"""Similarity (%) of every team season in the 2. Bundesliga and Eredivisie data to NEC 2025-2027 (average percentile profile of both seasons)."""
import numpy as np, pandas as pd
from run_build import IN, OUT
K = ["league", "season", "Team"]; D = pd.read_parquet("style_per_match.parquet"); ALL = IN + OUT + ["Counters", "Set Piece", "GK Build Up", "GK height"]
R = D.groupby(K)[ALL].mean().groupby(level=[0, 1]).rank(pct=True) * 100
B, E, NEC = "2. Bundesliga", "Eredivisie", "NEC Nijmegen"; NK = [(E, "25-26", NEC), (E, "26-27", NEC)]; REF = R.loc[NK].mean()
SIM = pd.DataFrame({n: 100 - (R[m] - REF[m]).abs().mean(axis=1) for n, m in (("all", ALL), ("in", IN), ("out", OUT))})
TK = [(B, "22-23", "1 FC Magdeburg"), (B, "23-24", "1 FC Magdeburg"), (B, "24-25", "1 FC Magdeburg"), (B, "25-26", "Hannover 96")]
OTHER = SIM.drop(index=NK).sort_values("all", ascending=False); REST = SIM.drop(index=NK + TK)
N_MATCH = D.groupby(["league", "season"]).match_id.nunique().sum()
if __name__ == "__main__":
    print(len(SIM), N_MATCH); print(OTHER.head(22).round(1)); print({k[1:]: list(OTHER.index).index(k) + 1 for k in TK}); print(SIM.loc[TK + NK].round(1)); print(REST.mean().round(1), REST.min().round(1), REST.max().round(1)); print(sorted(set(SIM.index.get_level_values(2))))
    a = {s: 100 - (R[ALL] - R.loc[(E, s, NEC), ALL]).abs().mean(axis=1) for s in ("25-26", "26-27")}; print("NEC v NEC", round(a["25-26"][NK[1]], 1)); m = ((a["25-26"] + a["26-27"]) / 2).drop(NK).sort_values(ascending=False); print("check, mean of two similarities:", [(k[1:], round(v, 1)) for k, v in m.head(12).items()])
