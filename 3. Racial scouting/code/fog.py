"""Waltzing Analytics fog style, matched to the original Racial Scouting visuals (01 to 48)."""
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

VIS = Path(__file__).resolve().parents[1] / "visuals"
VIS.mkdir(exist_ok=True)

CANVAS, INK, MUTED, MUTED2, HAIR = "#EDEEF0", "#1F2528", "#5C6870", "#8A979D", "#D3D8DB"
CORAL, STEEL, AMBER, SAGE, PLUM = "#D9704A", "#4A7896", "#C9963A", "#5E8C6A", "#8C6BA8"
PAINT = "#E2E6E9"
COH = {"Domestic European": "#A9B4BA", "Foreign European": INK, "SSA direct": CORAL,
       "SSA diaspora (Euro-born)": AMBER, "North Africa / MENA": STEEL, "Caribbean / Suriname": PLUM,
       "South America": SAGE, "East Asia": "#6FA3B8", "CONCACAF": "#9C7A5B"}
LABEL = {"Domestic European": "Domestic European", "Foreign European": "Foreign European",
         "SSA direct": "SSA Direct", "SSA diaspora (Euro-born)": "Euro-SSA Diaspora",
         "North Africa / MENA": "North Africa / MENA", "Caribbean / Suriname": "Caribbean / Suriname",
         "South America": "South America", "East Asia": "East Asia", "CONCACAF": "CONCACAF"}

plt.rcParams.update({
    "figure.facecolor": CANVAS, "axes.facecolor": CANVAS, "savefig.facecolor": CANVAS,
    "axes.edgecolor": HAIR, "axes.labelcolor": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.grid": True, "grid.color": HAIR, "grid.linewidth": .8, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": INK, "xtick.labelsize": 11, "ytick.labelsize": 12,
    "font.family": "DejaVu Sans", "legend.frameon": False, "axes.titlesize": 13, "axes.titleweight": "bold",
    "axes.titlelocation": "left",
})


def figure(eyebrow, title, subtitle, note, plot_rect=(0.15, 0.15, 0.79, 0.64)):
    fig = plt.figure(figsize=(16, 9), dpi=180)
    L, R = 0.05, 0.95
    fig.text(L, 0.955, eyebrow.upper(), fontsize=12.5, weight="bold", color=CORAL, va="top")
    fig.text(L, 0.92, title, fontsize=24, weight="bold", family="DejaVu Serif", color=INK, va="top")
    fig.text(L, 0.873, subtitle, fontsize=13, color=MUTED, va="top")
    fig.text(0.868, 0.953, "WALTZING ANALYTICS", fontsize=11, weight="bold", color=INK, va="top")
    fig.text(0.868, 0.931, "MARC LAMBERTS", fontsize=10, color=MUTED, va="top")
    fig.text(0.848, 0.958, "WA", fontsize=25, weight="bold", color=CORAL, va="top", ha="right")
    fig.add_artist(plt.Line2D([0.858, 0.858], [0.918, 0.962], color=MUTED2, lw=1.2))
    fig.add_artist(plt.Line2D([L, R], [0.072, 0.072], color=HAIR, lw=1.4))
    import textwrap
    lines = textwrap.wrap(note, 112)
    fig.text(L, 0.04 if len(lines) == 1 else 0.034, "\n".join(lines[:2]), fontsize=10.5, color=MUTED, va="center",
             linespacing=1.5)
    fig.text(R, 0.04, f"Marc Lamberts | Created on {date.today():%d-%m-%Y}", fontsize=10.5, color=MUTED,
             va="center", ha="right")
    ax = fig.add_axes(plot_rect) if plot_rect else None
    return fig, ax


def save(fig, name):
    fig.savefig(VIS / name, dpi=180, facecolor=CANVAS)
    plt.close(fig)
    print("  saved", name)


def repel(y, gap):
    """Spread label positions so no two are closer than gap."""
    y = np.asarray(y, float); o = np.argsort(y); z = y[o].copy()
    for _ in range(200):
        for k in range(1, len(z)):
            if z[k] - z[k - 1] < gap:
                m = (z[k] + z[k - 1]) / 2; z[k - 1], z[k] = m - gap / 2, m + gap / 2
    out = np.empty_like(z); out[o] = z
    return out
