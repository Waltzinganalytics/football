import numpy as np, pandas as pd, matplotlib.patheffects as pe, sys
from matplotlib.patches import Rectangle
from matplotlib.colors import to_rgb
from wa_all import render_all, second_color
from wa_providers import draw_provider_credit
from wa_elements import format_p
from analyse_players import M, POS, T5

G = pd.read_csv("position_gaps.csv"); J = pd.read_csv("mls_2026_t5_readiness.csv")
OUT = "charts"; B = lambda c, w=0.45: [pe.withStroke(linewidth=w, foreground=c)]
PS = {"Central Defender": "CB", "Full Back": "FB", "Midfield": "MID", "Wide Attacker": "WIDE", "Center Forward": "CF"}
NOTE_SC = "SkillCorner: MLS 2025 + 2026 vs Top 5 2025/26 + 2026/27. IMPECT: MLS 2026 vs Top 5 2026/27 to date. Players with 600+ minutes at the position."


def frame(s, w, h, eyebrow, title, sub, keys, note):
    fig, ax, fx, fy = s.setup_figure(w, h)
    s.draw_masthead(fig, ax, fx, fy, eyebrow, title, sub)
    s.draw_footer(fig, ax, fx, fy, "")
    draw_provider_credit(ax, fx, fy, s, keys)
    ax.text(fx(0.5), fy(0.68), note, transform=ax.transAxes, fontsize=7.4, color=s.MUTED, family=s.SANS, va="center")
    return fig, ax, fx, fy


def mix(c1, c2, t):
    a, b = np.array(to_rgb(c1)), np.array(to_rgb(c2)); return tuple(a + (b - a) * t)


# ---------------------------------------------------------------- 1. position x metric gap matrix
def gap_matrix(s):
    W, H = 12.0, 12.0
    fig, ax, fx, fy = frame(s, W, H, "MLS vs Top 5  ·  player level, by position",
                            "Where MLS players fall short off the ball",
                            "Gap between the MLS median and the Top 5 median at each position, in Top 5 standard deviations. Signed so + = better.",
                            ["skillcorner", "impect"], NOTE_SC)
    better = second_color(s)
    x0, colw, top, rh = 5.0, 1.25, 2.25, 0.44
    for j, pos in enumerate(POS):
        ax.text(fx(x0 + colw * (j + .5)), 1 - fy(top - 0.18), PS[pos], transform=ax.transAxes, ha="center", va="bottom",
                fontsize=9, color=s.INK, family=s.SANS, path_effects=B(s.INK, 0.4))
        ax.text(fx(x0 + colw * (j + .5)), 1 - fy(top - 0.02), pos, transform=ax.transAxes, ha="center", va="bottom",
                fontsize=6.6, color=s.MUTED, family=s.SANS)
    y = top + 0.1
    for pil in ["Intensity", "Commitment", "Awareness"]:
        y += 0.12
        ax.text(fx(0.5), 1 - fy(y + 0.14), pil.upper(), transform=ax.transAxes, va="center", fontsize=9, color=s.CORAL,
                family=s.SANS, path_effects=B(s.CORAL, 0.5))
        y += 0.36
        for k, (lab, p_, src, hib, unit) in M.items():
            if p_ != pil: continue
            yc = 1 - fy(y + rh / 2)
            ax.text(fx(0.5), yc + fy(0.06), lab, transform=ax.transAxes, va="center", fontsize=8.6, color=s.INK, family=s.SANS)
            ax.text(fx(0.5), yc - fy(0.12), f"{unit}  ·  {'SkillCorner' if src == 'SC' else 'IMPECT'}", transform=ax.transAxes,
                    va="center", fontsize=6.6, color=s.MUTED, family=s.SANS)
            for j, pos in enumerate(POS):
                r = G[(G.metric == k) & (G.pos == pos)].iloc[0]
                g = r.gap_sd; sig = r.p < 0.05
                t = min(abs(g) / 0.6, 1) * (1 if sig else 0.35)
                fc = mix(s.CANVAS, s.CORAL if g < 0 else better, 0.12 + 0.78 * t)
                ax.add_patch(Rectangle((fx(x0 + colw * j + 0.04), 1 - fy(y + rh - 0.03)), fx(colw - 0.08), fy(rh - 0.06),
                                       transform=ax.transAxes, fc=fc, ec="none"))
                lum = np.dot(fc, [0.299, 0.587, 0.114])
                tc = s.INK if (lum > 0.55) == (np.dot(to_rgb(s.INK), [0.299, 0.587, 0.114]) < 0.5) else s.CANVAS
                txt = f"{g:+.2f}"
                ax.text(fx(x0 + colw * (j + .5)), yc, txt, transform=ax.transAxes, ha="center", va="center", fontsize=8.8 if sig else 8,
                        color=tc if sig else s.MUTED, family=s.SANS, path_effects=B(tc, 0.4) if sig else None)
            y += rh
    # legend
    ly = 1 - fy(1.68); lx = fx(0.5)
    for i, (c, t) in enumerate([(s.CORAL, "MLS worse"), (better, "MLS better")]):
        ax.add_patch(Rectangle((lx + fx(i * 1.9), ly - fy(0.08)), fx(0.3), fy(0.16), transform=ax.transAxes, fc=mix(s.CANVAS, c, 0.8), ec="none"))
        ax.text(lx + fx(i * 1.9 + 0.4), ly, t, transform=ax.transAxes, va="center", fontsize=8, color=s.INK, family=s.SANS)
    ax.text(lx + fx(3.8), ly, "Faded = not significant (p ≥ .05, bootstrap over players)", transform=ax.transAxes,
            va="center", fontsize=8, color=s.MUTED, family=s.SANS)
    return fig


# ---------------------------------------------------------------- 2. off-ball HI by position, league dots
def hi_otip(s, k="hi_otip"):
    from analyse_players import load_sc
    sc = load_sc()
    W, H = 11.0, 7.0
    fig, ax, fx, fy = frame(s, W, H, "Off-ball intensity  ·  out of possession",
                            "MLS attackers do less running without the ball",
                            "High-intensity distance (>20 km/h) per 30 minutes out of possession, median player per league and position.",
                            ["skillcorner"], "SkillCorner physical: MLS 2025 + 2026 vs Top 5 2025/26 + 2026/27. Players with 600+ minutes at the position.")
    a = fig.add_axes([fx(2.4), fy(1.1), 1 - fx(2.4) - fx(0.6), 1 - fy(1.85) - fy(1.1)]); a.set_facecolor("none")
    for sp in a.spines.values(): sp.set_visible(False)
    a.tick_params(colors=s.MUTED, labelsize=8.5, length=0)
    med = sc.groupby(["pos", "lg"])[k].median().unstack()
    for i, pos in enumerate(POS):
        t = med.loc[pos, T5]; m = med.loc[pos, "MLS"]
        a.plot([t.min(), t.max()], [i, i], color=s.HAIR, lw=10, solid_capstyle="round", zorder=1)
        a.scatter(t, [i] * 5, s=26, color=s.MUTED2, zorder=2, lw=0)
        a.scatter([t.mean()], [i], s=120, marker="|", color=s.INK, zorder=3, lw=2)
        a.scatter([m], [i], s=110, color=s.CORAL, zorder=4, lw=0)
        r = G[(G.metric == k) & (G.pos == pos)].iloc[0]
        a.text(1.01, i, f"{r.gap_pct:+.0f}%", transform=a.get_yaxis_transform(), va="center", fontsize=10,
               color=s.CORAL if (r.gap_pct < 0 and r.p < .05) else s.INK, family=s.SANS,
               path_effects=B(s.CORAL if (r.gap_pct < 0 and r.p < .05) else s.INK, 0.4))
        lo_lg, hi_lg = t.idxmin(), t.idxmax()
        a.text(t.min(), i - 0.3, lo_lg, ha="center", va="center", fontsize=6.6, color=s.MUTED, family=s.SANS)
        a.text(t.max(), i - 0.3, hi_lg, ha="center", va="center", fontsize=6.6, color=s.MUTED, family=s.SANS)
    a.set_yticks(range(5)); a.set_yticklabels(POS, fontsize=9.5, color=s.INK, family=s.SANS)
    a.set_ylim(4.6, -0.6); a.grid(axis="x", color=s.HAIR, lw=0.6); a.grid(axis="y", visible=False); a.set_axisbelow(True)
    a.xaxis.set_major_formatter(lambda x, _: f"{x:.0f} m")
    a.text(1.01, -0.75, "MLS vs\nTop 5", transform=a.get_yaxis_transform(), fontsize=7.2, color=s.MUTED, family=s.SANS, va="bottom")
    ly = 1 - fy(1.62); lx = fx(2.4)
    ax.scatter([lx], [ly], s=70, color=s.CORAL, transform=ax.transAxes, lw=0)
    ax.text(lx + fx(0.13), ly, "MLS", transform=ax.transAxes, va="center", fontsize=8, color=s.INK, family=s.SANS)
    ax.scatter([lx + fx(0.9)], [ly], s=22, color=s.MUTED2, transform=ax.transAxes, lw=0)
    ax.text(lx + fx(1.03), ly, "each Top 5 league", transform=ax.transAxes, va="center", fontsize=8, color=s.INK, family=s.SANS)
    ax.scatter([lx + fx(2.55)], [ly], s=110, marker="|", color=s.INK, transform=ax.transAxes, lw=2)
    ax.text(lx + fx(2.68), ly, "Top 5 average", transform=ax.transAxes, va="center", fontsize=8, color=s.INK, family=s.SANS)
    return fig


# ---------------------------------------------------------------- 3. benchmark: the Top 5 bar per position
KEY = ["hi_otip", "spr_otip", "presses", "hi_trans", "aduels", "cpress", "sec_ball", "foul_duel"]
def bench(s):
    W, H = 13.0, 9.1
    fig, ax, fx, fy = frame(s, W, H, "Benchmark  ·  what an MLS player needs",
                            "The Top 5 bar, by position",
                            "Bar = level of a bottom-quartile Top 5 player at that position. Below it: MLS median and share of MLS players who already clear it.",
                            ["skillcorner", "impect"], NOTE_SC)
    x0, colw, top = 4.4, 1.62, 2.15
    for j, pos in enumerate(POS):
        ax.text(fx(x0 + colw * (j + .5)), 1 - fy(top), pos.upper(), transform=ax.transAxes, ha="center", va="bottom",
                fontsize=7.6, color=s.MUTED, family=s.SANS, path_effects=B(s.MUTED, 0.3))
    ax.plot([fx(0.5), 1 - fx(0.32)], [1 - fy(top + 0.08)] * 2, color=s.INK, lw=1, transform=ax.transAxes)
    y = top + 0.2; rh = 0.66
    for k in KEY:
        lab, pil, src, hib, unit = M[k]; yc = 1 - fy(y + rh / 2)
        ax.text(fx(0.5), yc + fy(0.1), lab, transform=ax.transAxes, va="center", fontsize=8.8, color=s.INK, family=s.SANS)
        ax.text(fx(0.5), yc - fy(0.11), f"{pil}  ·  {unit}", transform=ax.transAxes, va="center", fontsize=6.8, color=s.MUTED, family=s.SANS)
        for j, pos in enumerate(POS):
            r = G[(G.metric == k) & (G.pos == pos)].iloc[0]
            f = "{:.0f}" if r.t5_bar >= 20 else ("{:.1f}" if r.t5_bar >= 1 else "{:.2f}")
            meets = (r.mls_med >= r.t5_bar) if hib else (r.mls_med <= r.t5_bar)
            below_med = (r.mls_med < r.t5_med) if hib else (r.mls_med > r.t5_med)
            cx = fx(x0 + colw * (j + .5))
            ax.text(cx, yc + fy(0.1), f"{'≥' if hib else '≤'} {f.format(r.t5_bar)}", transform=ax.transAxes, ha="center", va="center",
                    fontsize=10, color=s.INK, family=s.SANS, path_effects=B(s.INK, 0.45))
            c = s.CORAL if (below_med and r.p < .05) else s.MUTED
            ax.text(cx, yc - fy(0.13), f"MLS {f.format(r.mls_med)}  ·  {r.mls_clear:.0f}% clear", transform=ax.transAxes, ha="center",
                    va="center", fontsize=7, color=c, family=s.SANS, path_effects=B(c, 0.25) if c == s.CORAL else None)
        y += rh
        ax.plot([fx(0.5), 1 - fx(0.32)], [1 - fy(y)] * 2, color=s.HAIR, lw=0.6, transform=ax.transAxes)
    ax.text(fx(0.5), 1 - fy(y + 0.3), "Coral = MLS median significantly below the Top 5 median at that position.", transform=ax.transAxes,
            fontsize=7.6, color=s.MUTED, family=s.SANS, va="center")
    return fig


# ---------------------------------------------------------------- 4. MLS 2026 players already at Top 5 level
def ready(s):
    W, H = 11.5, 12.3
    top3 = J.sort_values("ready", ascending=False).groupby("pos").head(3)
    top3["o"] = top3.pos.map({p: i for i, p in enumerate(POS)}); top3 = top3.sort_values(["o", "ready"], ascending=[True, False])
    fig, ax, fx, fy = frame(s, W, H, "Top 5 readiness  ·  MLS 2026",
                            "MLS players who already defend at Top 5 level",
                            "Mean percentile vs Top 5 players at the same position, across all 16 metrics. 50 = median Top 5 player.",
                            ["skillcorner", "impect"], "SkillCorner and IMPECT MLS 2026 linked by birth date and surname; 900+ minutes in both. Top 3 per position.")
    cols = [("PLAYER", 0.5, "left"), ("INTENSITY", 5.3, "center"), ("COMMITMENT", 6.9, "center"), ("AWARENESS", 8.5, "center"),
            ("OVERALL", 9.75, "center"), ("BARS", 10.85, "center")]
    top = 2.1
    for c, x, ha in cols:
        ax.text(fx(x), 1 - fy(top), c, transform=ax.transAxes, ha=ha, va="bottom", fontsize=7.4, color=s.MUTED, family=s.SANS, path_effects=B(s.MUTED, 0.3))
    ax.plot([fx(0.5), 1 - fx(0.32)], [1 - fy(top + 0.08)] * 2, color=s.INK, lw=1, transform=ax.transAxes)
    y = top + 0.12; rh = 0.44; cur = None
    for _, r in top3.iterrows():
        if r.pos != cur:
            cur = r.pos; y += 0.1
            ax.text(fx(0.5), 1 - fy(y + 0.14), r.pos.upper(), transform=ax.transAxes, va="center", fontsize=8.4, color=s.CORAL, family=s.SANS, path_effects=B(s.CORAL, 0.5))
            y += 0.32
        yc = 1 - fy(y + rh / 2)
        ax.text(fx(0.5), yc + fy(0.07), r.name_im, transform=ax.transAxes, va="center", fontsize=9.2, color=s.INK, family=s.SANS, path_effects=B(s.INK, 0.3))
        ax.text(fx(0.5), yc - fy(0.12), r.team_im, transform=ax.transAxes, va="center", fontsize=7, color=s.MUTED, family=s.SANS)
        for pil, x in (("Intensity", 5.3), ("Commitment", 6.9), ("Awareness", 8.5)):
            v = r["pil_" + pil]; bw = 1.3
            ax.add_patch(Rectangle((fx(x - bw / 2), yc - fy(0.06)), fx(bw), fy(0.12), transform=ax.transAxes, fc=s.HAIR, ec="none"))
            ax.add_patch(Rectangle((fx(x - bw / 2), yc - fy(0.06)), fx(bw * v / 100), fy(0.12), transform=ax.transAxes,
                                   fc=s.CORAL if v >= 50 else s.MUTED2, ec="none"))
            ax.plot([fx(x)] * 2, [yc - fy(0.11), yc + fy(0.11)], color=s.INK, lw=0.8, transform=ax.transAxes)
            ax.text(fx(x + bw / 2 + 0.06), yc, f"{v:.0f}", transform=ax.transAxes, va="center", fontsize=7.6, color=s.MUTED, family=s.SANS)
        ax.text(fx(9.75), yc, f"{r.ready:.0f}", transform=ax.transAxes, ha="center", va="center", fontsize=11, color=s.INK, family=s.SANS, path_effects=B(s.INK, 0.5))
        ax.text(fx(10.85), yc, f"{int(r.bars_cleared)}/16", transform=ax.transAxes, ha="center", va="center", fontsize=9, color=s.INK, family=s.SANS)
        y += rh
    ax.text(fx(0.5), 1 - fy(y + 0.3), "Bars = Top 5 bottom-quartile bars cleared (of 16). Tick on each bar = Top 5 median (50th percentile).",
            transform=ax.transAxes, fontsize=7.6, color=s.MUTED, family=s.SANS, va="center")
    return fig


CH = [("05_player_gap_matrix", gap_matrix), ("06_offball_hi_by_position", hi_otip),
      ("07_position_benchmarks", bench), ("08_mls_2026_t5_ready", ready)]
if __name__ == "__main__":
    th = ["Fog"] if "fog" in sys.argv else None
    for n, f in CH:
        print(render_all(f, n, OUT, themes=th))
