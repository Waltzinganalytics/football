"""Big first 9 vs last 6 scorecard strip for Waltzing Analytics fog charts."""
from matplotlib.patches import FancyBboxPatch, Rectangle
from xdanger.reports import style as S

DH = 1.65  # extra figure height the strip needs


def _delta(v1, v2, kind):
    if kind == "pct":
        if v1 == 0: return "new"
        return f"{(v2 / v1 - 1) * 100:+.0f}%".replace("-", "−")
    if kind == "pp":
        return f"{(v2 - v1) * 100:+.0f} pp".replace("-", "−")
    if kind == "abs1": return f"{v2 - v1:+.1f}".replace("-", "−")
    if kind == "abs0": return f"{v2 - v1:+.0f}".replace("-", "−")
    return f"{v2 - v1:+.2f}".replace("-", "−")


def strip(bg, C, w, h, items, top=None, left=0.65, right=None, gap=0.22, ch=1.38):
    """items: (label, first9, last6, good, fmt, kind). good: 1 higher is better, -1 lower is better, 0 neutral.
    kind: pct (relative change), pp (percentage points, values are fractions), abs."""
    top = top if top is not None else h - 2.05
    right = right if right is not None else w - 0.65
    n = len(items); cw = (right - left - gap * (n - 1)) / n
    for i, (lab, v1, v2, good, fmt, kind) in enumerate(items):
        x = left + i * (cw + gap); y0 = top - ch
        if good == 0: col = C["BLUE"]
        else:
            worse = (v2 < v1) if good == 1 else (v2 > v1)
            col = C["CORAL"] if worse else C["TEAL"]
        bg.add_patch(FancyBboxPatch((x, y0), cw, ch, boxstyle="round,pad=0,rounding_size=0.06", fc="#F5F8F9", ec=C["HAIR"], lw=1, zorder=1))
        bg.add_patch(Rectangle((x, y0 + 0.06), 0.075, ch - 0.12, color=col, lw=0, zorder=2))
        bg.text(x + 0.25, top - 0.27, lab.upper(), fontsize=8.8, color=C["MUTED2"], va="center", zorder=3, path_effects=S.bold(8.8, C["MUTED2"]))
        f = (lambda v: fmt.format(v * 100)) if kind == "pp" else (lambda v: fmt.format(v))
        s1, s2 = f(v1).replace("-", "\u2212"), f(v2).replace("-", "\u2212")
        bg.text(x + 0.25, top - 0.8, s1, fontsize=17, color=C["MUTED2"], va="center", zorder=3)
        bg.text(x + 0.25, top - 1.17, "FIRST 9", fontsize=7.5, color=C["MUTED"], va="center", zorder=3)
        xa = x + 0.25 + len(s1) * 0.125 + 0.08 + (0.1 if "%" in s1 else 0)
        bg.annotate("", xy=(xa + 0.26, top - 0.8), xytext=(xa, top - 0.8), arrowprops=dict(arrowstyle="-|>", color=C["MUTED"], lw=1.6, mutation_scale=12), zorder=3)
        xl = xa + 0.36
        fs = 27 if len(s2) <= 4 else 23
        dtxt = _delta(v1, v2, kind); badge_w = len(dtxt) * 0.105 + 0.35
        while xl + len(s2) * fs * 0.0082 > x + cw - 0.25 - badge_w and fs > 15: fs -= 1
        bg.text(xl, top - 0.8, s2, fontsize=fs, color=col, va="center", zorder=3, fontweight="bold", path_effects=S.bold(fs, col))
        bg.text(xl, top - 1.17, "LAST 6", fontsize=7.5, color=col, va="center", zorder=3, path_effects=S.bold(7.5, col))
        bg.text(x + cw - 0.2, top - 0.8, _delta(v1, v2, kind), fontsize=12.5, color="white", ha="right", va="center", zorder=4, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.38,rounding_size=0.22", fc=col, ec="none"))
