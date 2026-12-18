"""Charts T76-T77: within-country test. Same European passport, compared by heritage."""
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import charts as C
from charts import chart, figure, SRC, CANVAS, INK, STEEL
from charts2 import B

COUNTRIES = ["France", "Netherlands", "Belgium", "England", "Portugal", "Germany", "Spain", "Italy"]
COLS = ["Passport only", "+ Sub-Saharan Africa", "+ North Africa / Middle East", "+ Caribbean", "+ South America"]
REGION_OF = {"+ Sub-Saharan Africa": "Sub-Saharan Africa", "+ North Africa / Middle East": "North Africa / Middle East",
             "+ Caribbean": "Caribbean", "+ South America": "South America"}
MIN_N = 100


def W():
    d = B().copy()
    d["eu_nat"] = np.where(d.nat1_reg.eq("Europe"), d.nat1, np.where(d.nat2_reg.eq("Europe"), d.nat2, None))
    d["gk"] = d.pos8.eq("GK")
    d["att"] = d.pos8.isin(["Winger", "Striker"])
    return d


def table(metric):
    d = W()
    val, num = pd.DataFrame(index=COUNTRIES, columns=COLS, dtype=float), pd.DataFrame(index=COUNTRIES, columns=COLS, dtype=float)
    for X in COUNTRIES:
        base = d[(d.ptype == "European") & ((d.nat1 == X) | (d.nat2 == X))]
        val.loc[X, "Passport only"], num.loc[X, "Passport only"] = 100 * base[metric].mean(), len(base)
        for col, reg in REGION_OF.items():
            s = d[(d.ptype == "Diaspora") & (d.eu_nat == X) & (d.origin_region == reg)]
            if len(s) >= MIN_N:
                val.loc[X, col], num.loc[X, col] = 100 * s[metric].mean(), len(s)
    return val, num


def heat(metric, eyebrow, title, subtitle, vmax, dark):
    val, num = table(metric)
    fig, ax = figure(eyebrow, title, subtitle,
                     f"Note: rows = the player's European passport, columns = his non-European heritage. Blank: fewer than {MIN_N} arrivals. "
                     "Unique players give the same picture. Source: Transfermarkt, arrivals 2011-12 to 2025-26.",
                     (0.17, 0.1, 0.79, 0.66))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("f", [CANVAS, "#9FC1D4", STEEL, INK])
    ax.imshow(val.values.astype(float), cmap=cm, aspect="auto", vmin=0, vmax=vmax)
    lum = lambda v: np.dot(cm(min(v / vmax, 1))[:3], [.299, .587, .114])
    for i, X in enumerate(COUNTRIES):
        for j, c in enumerate(COLS):
            v = val.loc[X, c]
            if pd.isna(v):
                ax.text(j, i, "-", ha="center", va="center", fontsize=12, color=C.MUTED2)
                continue
            light = lum(v) < .5
            ax.text(j, i - .1, f"{v:.1f}%", ha="center", va="center", fontsize=13.5, weight="bold",
                    color="white" if light else INK)
            ax.text(j, i + .26, f"n = {int(num.loc[X, c]):,}", ha="center", va="center", fontsize=9.5,
                    color="white" if light else INK, alpha=.85)
    ax.set_xticks(range(len(COLS)), COLS, fontsize=11.5, weight="bold")
    ax.set_yticks(range(len(COUNTRIES)), COUNTRIES, fontsize=12.5, weight="bold")
    ax.xaxis.tick_top()
    ax.grid(False)
    ax.tick_params(length=0)
    return fig


@chart(76, "within_country_goalkeepers")
def t76():
    return heat("gk", "RECRUITMENT  |  POSITIONS  |  WITHIN-COUNTRY TEST",
                "Same passport, same country: the goalkeeper gap stays",
                "Share of arrivals signed as goalkeeper, by European passport (rows) and heritage of dual nationals (columns).",
                vmax=18, dark=11)


@chart(77, "within_country_wingers_strikers")
def t77():
    return heat("att", "RECRUITMENT  |  POSITIONS  |  WITHIN-COUNTRY TEST",
                "Same passport, same country: more wingers and strikers",
                "Share of arrivals signed as winger or striker, by European passport (rows) and heritage of dual nationals (columns).",
                vmax=60, dark=40)


if __name__ == "__main__":
    for num, run in C.REG:
        if num in (76, 77):
            run()
