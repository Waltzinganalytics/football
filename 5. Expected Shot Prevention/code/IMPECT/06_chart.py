"""24_opta_vs_impect, all seven themes -> ../Visuals/<Theme>/"""
import importlib
import json
import sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
base = importlib.import_module("06_charts")
q, rep = pd.read_csv(HERE / "data/compare_opta.csv"), json.load(open(HERE / "data/compare_report.json"))
# keeper, season -> label offset in points, alignment
LAB = {("Mattijs Branderhorst", "2024-2025"): (-9, 4, "right"), ("Mattijs Branderhorst", "2025-2026"): (9, -2, "left"), ("Etienne Vaessen", "2025-2026"): (-9, 2, "right"),
       ("Kayne van Oevelen", "2025-2026"): (-9, 4, "right"), ("Vasilios Barkas", "2025-2026"): (-9, 0, "right"),
       ("Fabian de Keijzer", "2024-2025"): (9, 0, "left"), ("Ronald Koeman Jr.", "2025-2026"): (9, -2, "left"), ("Joël Drommel", "2025-2026"): (9, 0, "left")}


def compare(s):
    W, H = 9.6, 10.4
    r, (lo, hi) = rep["same_matches"]["pae"]
    fig, ax, fx, fy = base.frame(s, "Eredivisie 2024/25 and 2025/26 | Goalkeepers, 900+ minutes", "Two data providers, one story",
                                 "xShots prevented above expected per 90, from Opta and from IMPECT events", W, H,
                                 [f"Each dot is one keeper in one season, {rep['keeper_seasons']} in total, on the same matches. Correlation {r:.2f} (95% interval {lo:.2f} to {hi:.2f}).",
                                  "Dashed line: the same score from both providers. Both models are built the same way, each on its own provider's events."])
    base.draw_provider_credit(ax, fx, lambda v: fy(v), s, ["opta", "impect"])
    a = base.panel(fig, s, fx, fy, 1.2, 1.95, 7.8, 6.45, "both")
    m = .43
    a.plot([-m, m], [-m, m], color=s.MUTED, ls=(0, (3, 3)), lw=1); a.axhline(0, color=s.HAIR, lw=1.4); a.axvline(0, color=s.HAIR, lw=1.4)
    k = [(n, y) in LAB for n, y in zip(q.name_opta, q.season)]
    a.scatter(q.pae_opta, q.pae_impect, s=52, color=s.INK, alpha=.55, edgecolor=s.CANVAS, lw=.8, zorder=4)
    a.scatter(q.pae_opta[k], q.pae_impect[k], s=80, color=s.CORAL, edgecolor=s.CANVAS, lw=.8, zorder=5)
    for x in q[k].itertuples():
        dx, dy, ha = LAB[(x.name_opta, x.season)]
        a.annotate(f"{x.name_opta} {x.season[2:4]}/{x.season[-2:]}", (x.pae_opta, x.pae_impect), (dx, dy), textcoords="offset points", ha=ha, va="center",
                   fontsize=9, color=s.INK, family=s.SANS, zorder=6)
    a.set_xlim(-.3, m); a.set_ylim(-.33, m)
    a.set_xlabel("Opta", color=s.MUTED, fontsize=10); a.set_ylabel("IMPECT", color=s.MUTED, fontsize=10)
    return fig


if __name__ == "__main__":
    base.render_all(compare, "24_opta_vs_impect", base.OUT, themes=["Fog"] if "--fog" in sys.argv else None)
