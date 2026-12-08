"""Shared helpers and data for the Feyenoord question charts (Waltzing Analytics fog style)."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle, FancyBboxPatch
from xdanger.reports import style as S
from delta import strip, DH

S.use("fog", source="Data: IMPECT", author="Marc Lamberts"); C = S.colors()
FINAL = "visuals"
OUT = FINAL + "/_build"; os.makedirs(OUT, exist_ok=True)
SRC = "Data: IMPECT | Eredivisie 2026-2027, 134 matches to 6 Dec | xDanger 3.1 | definitions on the last page"
G = "lake/gold/impect/Eredivisie 2026-2027"
SP = "out"
FID, F = 405, "Feyenoord Rotterdam"
B = lambda s, c: dict(path_effects=S.bold(s, c))
SHORT = {"Go Ahead Eagles Deventer": "Go Ahead Eagles", "SC Cambuur Leeuwarden": "Cambuur", "FC Twente Enschede": "Twente", "Feyenoord Rotterdam": "Feyenoord",
         "Excelsior Rotterdam": "Excelsior", "Sparta Rotterdam": "Sparta", "PSV Eindhoven": "PSV", "Ajax Amsterdam": "Ajax", "AZ Alkmaar": "AZ", "SC Heerenveen": "Heerenveen",
         "Fortuna Sittard": "Fortuna Sittard", "FC Groningen": "Groningen", "NEC Nijmegen": "NEC", "PEC Zwolle": "PEC Zwolle", "FC Utrecht": "Utrecht", "SC Telstar": "Telstar",
         "ADO Den Haag": "ADO Den Haag", "Willem II Tilburg": "Willem II"}
sn = lambda x: SHORT.get(x, x)
TL = {"Go Ahead Eagles": "GA Eagles", "Fortuna Sittard": "Fortuna", "ADO Den Haag": "ADO", "PEC Zwolle": "PEC"}

TM = pd.read_csv(f"{SP}/team_matches.csv")
TT = pd.read_csv(f"{SP}/team_table.csv").set_index("team")
fm = TM[TM.team == F].sort_values("date").reset_index(drop=True)
FIRST, LAST = set(fm.match_id.iloc[:9]), set(fm.match_id.iloc[9:])
ORDER = list(fm.match_id)
per_ = lambda mid: "f" if mid in FIRST else "l"


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=200, facecolor=C["CANVAS"]); plt.close(fig); print(name)


def setup(w, h, eyebrow, title, sub, source=SRC):
    S.SOURCE = source
    return S.setup(w, h, eyebrow, title, sub)


def pax(fig, w, h, l, b, wd, ht):
    a = fig.add_axes([l / w, b / h, wd / w, ht / h]); a.set_facecolor(C["CANVAS"]); return a


def clean(a, grid="x"):
    for s in a.spines.values(): s.set_visible(False)
    a.tick_params(length=0, colors=C["MUTED2"], labelsize=9.5)
    if grid: a.grid(axis=grid, color=C["HAIR"], lw=.8); a.set_axisbelow(True)


def lbl(a, x, y, s, size=10.5, color=None, **kw):
    color = color or C["CORAL"]; a.text(x, y, s, fontsize=size, color=color, **B(size, color), **kw)


def vpitch(a, lc=None, lw=1.1, ymin=-1):
    lc = lc or C["MUTED"]
    L = lambda xs, ys: a.plot([-y for y in ys], xs, color=lc, lw=lw, zorder=1)
    L([0, 52.5, 52.5, 0, 0], [-34, -34, 34, 34, -34])
    L([52.5, 36, 36, 52.5], [-20.16, -20.16, 20.16, 20.16]); L([52.5, 47, 47, 52.5], [-9.16, -9.16, 9.16, 9.16])
    a.plot([-3.66, 3.66], [52.5, 52.5], color=C["CREAM"], lw=3, zorder=1)
    a.scatter(0, 41.5, s=5, color=lc); a.add_patch(Arc((0, 41.5), 18.3, 18.3, theta1=217, theta2=323, color=lc, lw=lw))
    a.add_patch(Arc((0, 0), 18.3, 18.3, theta1=0, theta2=180, color=lc, lw=lw))
    a.set_xlim(-35, 35); a.set_ylim(ymin, 54); a.set_aspect("equal"); a.axis("off")


def pitch(a, lc=None, lw=1.1):
    lc = lc or C["MUTED"]
    L = lambda xs, ys: a.plot(xs, ys, color=lc, lw=lw, zorder=1)
    L([-52.5, 52.5, 52.5, -52.5, -52.5], [-34, -34, 34, 34, -34]); L([0, 0], [-34, 34])
    for s in (1, -1):
        L([s * 52.5, s * 36, s * 36, s * 52.5], [-20.16, -20.16, 20.16, 20.16]); L([s * 52.5, s * 47, s * 47, s * 52.5], [-9.16, -9.16, 9.16, 9.16])
    a.add_patch(Arc((0, 0), 18.3, 18.3, color=lc, lw=lw))
    a.set_xlim(-54, 54); a.set_ylim(-35.5, 35.5); a.set_aspect("equal"); a.axis("off")


def legend_items(bg, x, y, items, step=1.9):
    for i, (t, col, kind) in enumerate(items):
        xx = x + i * step
        if kind == "bar": bg.add_patch(Rectangle((xx, y - 0.08), 0.22, 0.16, color=col))
        elif kind == "line": bg.plot([xx, xx + 0.28], [y, y], color=col, lw=2.5)
        elif kind == "ring": bg.scatter(xx + 0.11, y, s=60, facecolor=C["CANVAS"], edgecolor=col, lw=2)
        else: bg.scatter(xx + 0.11, y, s=60, color=col)
        bg.text(xx + 0.34, y, t, va="center", fontsize=9.5, color=C["CREAM"])


def match_labels(f=None):
    f = fm if f is None else f
    return [f"{TL.get(sn(r.opp), sn(r.opp))}\n{'H' if r.home else 'A'}" for _, r in f.iterrows()]


def shade_last6(a, n=15):
    a.axvspan(8.5, n - 0.5, color=C["TRACK"], lw=0, zorder=0)
