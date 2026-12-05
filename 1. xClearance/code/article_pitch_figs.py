"""xClearance article: pitch maps for Results 4.2 to 4.4, with article branding.

Re-renders three existing pitch charts (all four leagues pooled) with xClearance eyebrows and
the article source line, and copies the average-vector map from pitch_averages.py.

Run:  python article_pitch_figs.py
Out:  visuals/article/pitch_zone_relief.png, pitch_average_vectors.png,
      pitch_bin_value_relief.png, pitch_bin_shot_risk.png
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import opta_bin_map as bm
import opta_charts as oc
from wa_style import CANVAS

ROOT = Path(__file__).parent
IMG = ROOT / "visuals" / "article"
SRC_ALL = "Data: Opta, all four NED & BEL leagues pooled, 2024/25-2026/27 | Model: Waltzing Analytics xClearance"
RENAME = {
    "01_pitch_zone_relief.png": ("pitch_zone_relief.png", "xClearance | Relief by starting zone"),
    "24_pitch_bin_value_relief.png": ("pitch_bin_value_relief.png", "xClearance | Execution value by landing spot"),
    "25_pitch_bin_value_shot_risk.png": ("pitch_bin_shot_risk.png", "xClearance | Shot risk by landing spot"),
}
_current = {}


def _save(fig, name):
    out = RENAME[name][0]
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / out, dpi=200, facecolor=CANVAS)
    plt.close(fig)
    print("saved", out)


def _frame(w, h, eyebrow, title, sub, src=None):
    return _orig_frame(w, h, _current["eyebrow"], title, sub, src=SRC_ALL)


_orig_frame = oc.frame


def main():
    df = pd.read_parquet(oc.OUT / "scored.parquet")
    oc.save, oc.frame = _save, _frame
    _current["eyebrow"] = RENAME["01_pitch_zone_relief.png"][1]
    oc.chart_01_pitch_zone_relief(df)

    bm.save, bm.SRC = _save, SRC_ALL
    orig_draw = bm.draw_bin_map

    def draw(*args, **kw):
        kw["eyebrow"] = RENAME[kw["out_name"]][1]
        return orig_draw(*args, **kw)

    bm.draw_bin_map = draw
    bm.main()

    shutil.copy(ROOT / "visuals" / "04_pitch_average_vectors.png", IMG / "pitch_average_vectors.png")
    print("copied pitch_average_vectors.png")


if __name__ == "__main__":
    main()
