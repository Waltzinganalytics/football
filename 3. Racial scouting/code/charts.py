"""WA fog charts: 15 years of arrivals into the Top 5 and the next 7 European leagues (Transfermarkt)."""
import functools
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fog import figure, CANVAS, INK, MUTED, MUTED2, HAIR, CORAL, STEEL, AMBER, SAGE, PLUM, PAINT  # noqa: E402

DATA = BASE / "data"
OUT = BASE / "visuals"
OUT.mkdir(exist_ok=True)
SRC = "Source: Transfermarkt, arrivals 2011-12 to 2025-26 (summer + winter), loan returns and own-academy moves excluded."
TOP5 = ["Premier League", "LaLiga", "Serie A", "Bundesliga", "Ligue 1"]
NEXT7 = ["Eredivisie", "Liga Portugal", "Pro League", "Süper Lig", "Austrian Bundesliga", "Superliga", "Scottish Premiership"]
NEXT7_COUNTRIES = ["Netherlands", "Portugal", "Belgium", "Türkiye", "Austria", "Denmark", "Scotland"]
TOP5_COUNTRIES = ["England", "Spain", "Italy", "Germany", "France"]
REGC = {"Sub-Saharan Africa": CORAL, "North Africa / Middle East": STEEL, "South America": SAGE, "Caribbean": PLUM,
        "North & Central America": "#9C7A5B", "Asia & Oceania": "#6FA3B8", "Europe": "#A9B4BA"}
REGS = ["South America", "Sub-Saharan Africa", "North Africa / Middle East", "North & Central America", "Asia & Oceania", "Caribbean"]
TYPEC = {"European": "#A9B4BA", "Non-European": CORAL, "Diaspora": AMBER}
BLOCKC = {"Top 5": INK, "Next 7": CORAL}
REG = []


def chart(num, slug):
    def deco(fn):
        @functools.wraps(fn)
        def run():
            try:
                fig = fn()
                fig.savefig(OUT / f"T{num:02d}_{slug}_fog.png", dpi=180, facecolor=CANVAS)
                plt.close(fig)
                print("  saved", f"T{num:02d}_{slug}")
                return True
            except Exception:  # noqa: BLE001
                print("  FAILED", num, slug); traceback.print_exc(); plt.close("all")
                return False
        REG.append((num, run))
        return run
    return deco


@functools.lru_cache(None)
def A():
    d = pd.read_csv(DATA / "arrivals_clean.csv")
    for c in ["nat1", "nat2", "origin_country", "from_country"]:
        d[c] = d[c].replace({"Korea, South": "South Korea", "Cote d'Ivoire": "Ivory Coast", "Curacao": "Curaçao"})
    d["ptype"] = d.player_type.str.replace(r" \(.*", "", regex=True)
    d["noneu"] = d.ptype.ne("European")
    d["direct"] = d.ptype.eq("Non-European") & d.source_club_outside_europe
    d["via_eu"] = d.ptype.eq("Non-European") & ~d.source_club_outside_europe
    d["out_eu_club"] = d.source_club_outside_europe
    d["pos3"] = d.position.map(pos_group)
    d["from_block"] = np.select([d.from_country.isin(TOP5_COUNTRIES), d.from_country.isin(NEXT7_COUNTRIES)], ["Top 5 country", "Next 7 country"], "Other")
    return d


def pos_group(p):
    p = str(p)
    if "Goalkeeper" in p:
        return "GK"
    if "Back" in p or "Defender" in p or "Sweeper" in p:
        return "Defence"
    if "Midfield" in p:
        return "Midfield"
    return "Attack"


def lbl(s):
    return f"{s % 100:02d}-{(s + 1) % 100:02d}"


def tidy(ax, grid="y"):
    ax.grid(axis="x" if grid == "y" else "y", visible=False)
    ax.tick_params(length=0)


def seasons_axis(ax, d):
    ss = sorted(d.season.unique())
    ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=10)


def share_by(d, col, by=("season",)):
    return 100 * d.groupby(list(by))[col].mean()


def endlabel(ax, x, y, text, color, dy=0):
    ax.text(x + .25, y + dy, text, color=color, fontsize=11.5, weight="bold", va="center")


# ---------------------------------------------------------------- 1. the big picture

@chart(1, "hero_non_european_share_top5_vs_next7")
def t01():
    d = A()
    fig, ax = figure("RECRUITMENT  |  15 SEASONS  |  TOP 5 VS NEXT 7",
                     "Share of arrivals with a non-European passport, 2011-12 to 2025-26",
                     "Arrivals with at least one non-European nationality (non-European + dual nationals), as % of all arrivals per season.",
                     SRC, (0.07, 0.12, 0.83, 0.68))
    for b, c in BLOCKC.items():
        s = share_by(d[d.block == b], "noneu")
        ax.plot(s.index, s.values, color=c, lw=3, marker="o", ms=6)
        endlabel(ax, s.index[-1], s.values[-1], f"{b}  {s.values[-1]:.0f}%", c)
        ax.text(s.index[0] - .25, s.values[0], f"{s.values[0]:.0f}%", color=c, fontsize=11, ha="right", va="center", weight="bold")
    seasons_axis(ax, d); ax.set_ylabel("% of arrivals", fontsize=12); ax.set_xlim(2010.4, 2026.6)
    tidy(ax)
    return fig


@chart(2, "arrivals_by_type_stacked_top5_next7")
def t02():
    d = A()
    fig, _ = figure("RECRUITMENT  |  WHO ARRIVES",
                    "Arrivals by passport type, season by season",
                    "Share of all arrivals: European passport only, non-European passport only, or dual European + non-European (diaspora).",
                    SRC, None)
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax = fig.add_axes((0.06 + k * 0.47, 0.13, 0.41, 0.64))
        t = 100 * pd.crosstab(d[d.block == b].season, d[d.block == b].ptype, normalize="index")[["Non-European", "Diaspora", "European"]]
        ax.stackplot(t.index, *[t[c] for c in t.columns], colors=[TYPEC[c] for c in t.columns], alpha=.9, lw=0)
        y = 0
        for c in t.columns:
            v = t[c].iloc[-1]
            ax.text(t.index[-1] - .2, y + v / 2, f"{c} {v:.0f}%", ha="right", va="center", fontsize=10.5, weight="bold",
                    color="white" if c != "European" else INK)
            y += v
        ax.set_title(b, fontsize=15, color=BLOCKC[b])
        ax.set_ylim(0, 100); ax.set_xlim(t.index.min(), t.index.max())
        ss = list(t.index)[::2]; ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=9.5)
        ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
        tidy(ax)
    return fig


@chart(3, "direct_from_outside_europe_share")
def t03():
    d = A()
    fig, ax = figure("RECRUITMENT  |  DIRECT IMPORTS",
                     "Arrivals signed straight from a club outside Europe",
                     "Share of all arrivals whose previous club was outside Europe (any passport), per season.",
                     SRC, (0.07, 0.12, 0.83, 0.68))
    for b, c in BLOCKC.items():
        s = share_by(d[d.block == b], "out_eu_club")
        ax.plot(s.index, s.values, color=c, lw=3, marker="o", ms=6)
        endlabel(ax, s.index[-1], s.values[-1], f"{b}  {s.values[-1]:.1f}%", c)
    seasons_axis(ax, d); ax.set_ylabel("% of arrivals", fontsize=12); ax.set_xlim(2010.4, 2026.6); ax.set_ylim(bottom=0)
    tidy(ax)
    return fig


@chart(4, "pathway_direct_vs_via_europe")
def t04():
    d = A()
    d = d[d.ptype == "Non-European"]
    fig, ax = figure("RECRUITMENT  |  THE PATHWAY",
                     "Non-European players: signed from outside Europe or inside it?",
                     "Non-European-passport arrivals only. Share signed directly from a club outside Europe, per season.",
                     "Note: the rest came from a club already in Europe, often a stepping-stone league. " + SRC, (0.07, 0.12, 0.83, 0.68))
    for b, c in BLOCKC.items():
        s = share_by(d[d.block == b], "out_eu_club")
        ax.plot(s.index, s.values, color=c, lw=3, marker="o", ms=6)
        endlabel(ax, s.index[-1], s.values[-1], f"{b}  {s.values[-1]:.0f}%", c)
    seasons_axis(ax, d); ax.set_ylabel("% signed from outside Europe", fontsize=12); ax.set_xlim(2010.4, 2026.6); ax.set_ylim(0, 100)
    tidy(ax)
    return fig


@chart(5, "heatmap_league_by_season_non_european_share")
def t05():
    d = A()
    t = share_by(d, "noneu", ("league", "season")).unstack().reindex(TOP5 + NEXT7)
    fig, ax = figure("RECRUITMENT  |  LEAGUE BY SEASON",
                     "Non-European-passport share of arrivals, every league and season",
                     "Arrivals with at least one non-European nationality, % of each league's arrivals in that season.",
                     SRC, (0.17, 0.1, 0.78, 0.7))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("f", [CANVAS, "#F0C2AE", CORAL, "#8E3A1E"])
    ax.imshow(t.values, cmap=cm, aspect="auto", vmin=10, vmax=60)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.values[i, j]
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=10, color="white" if v > 42 else INK)
    ax.set_xticks(range(t.shape[1]), [lbl(s) for s in t.columns], fontsize=10)
    ax.set_yticks(range(t.shape[0]), t.index, fontsize=11)
    ax.axhline(4.5, color=INK, lw=2)
    ax.xaxis.tick_top(); ax.grid(False); ax.tick_params(length=0)
    return fig


@chart(6, "league_ranking_three_measures")
def t06():
    d = A()
    g = d.groupby("league").agg(noneu=("noneu", "mean"), direct=("out_eu_club", "mean"),
                                dia=("ptype", lambda s: (s == "Diaspora").mean()), n=("noneu", "size")) * [100, 100, 100, 1]
    g = g.sort_values("noneu")
    fig, ax = figure("RECRUITMENT  |  15 SEASONS POOLED  |  BY LEAGUE",
                     "Which leagues recruit most from outside Europe",
                     "All arrivals 2011-12 to 2025-26. Bars: non-European-passport share. Coral dot: signed from a club outside Europe. Amber dot: dual nationals.",
                     SRC, (0.2, 0.12, 0.74, 0.68))
    y = np.arange(len(g))
    ax.barh(y, g.noneu, color=[INK if l in TOP5 else "#A9B4BA" for l in g.index], height=.65)
    ax.scatter(g.direct, y, color=CORAL, s=90, zorder=3, edgecolor=CANVAS)
    ax.scatter(g.dia, y, color=AMBER, s=90, zorder=3, edgecolor=CANVAS, marker="D")
    for i, (l, r) in enumerate(g.iterrows()):
        ax.text(r.noneu + .6, i, f"{r.noneu:.0f}%", va="center", fontsize=10.5, weight="bold")
    ax.set_yticks(y, [f"{l}  ({int(r.n):,})" for l, r in g.iterrows()], fontsize=11)
    ax.set_xlabel("% of arrivals (dark bar = Top 5 league)", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(7, "slope_first_vs_last_three_seasons")
def t07():
    d = A()
    early = share_by(d[d.season <= 2013], "noneu", ("league",))
    late = share_by(d[d.season >= 2023], "noneu", ("league",))
    fig, ax = figure("RECRUITMENT  |  THEN AND NOW",
                     "Non-European-passport share: 2011-14 against 2023-26",
                     "Share of arrivals with a non-European nationality. Left = first three seasons pooled, right = last three seasons pooled.",
                     SRC, (0.25, 0.1, 0.5, 0.72))
    from fog import repel
    yl, yr = repel(early.reindex(TOP5 + NEXT7).values, 2.0), repel(late.reindex(TOP5 + NEXT7).values, 2.0)
    for (l, a), b, ya, yb in zip(early.reindex(TOP5 + NEXT7).items(), late.reindex(TOP5 + NEXT7).values, yl, yr):
        c = INK if l in TOP5 else CORAL
        ax.plot([0, 1], [a, b], color=c, lw=2.2, marker="o")
        ax.text(-.04, ya, f"{l}  {a:.0f}%", ha="right", va="center", fontsize=10.5, color=c, weight="bold")
        ax.text(1.04, yb, f"{b:.0f}%  {l}", ha="left", va="center", fontsize=10.5, color=c, weight="bold")
    ax.set_xticks([0, 1], ["2011-12 to 2013-14", "2023-24 to 2025-26"], fontsize=12, weight="bold")
    ax.set_yticks([]); ax.set_xlim(-.02, 1.02); ax.grid(False)
    for x in (0, 1):
        ax.axvline(x, color=HAIR, lw=1)
    return fig


@chart(8, "small_multiples_by_league")
def t08():
    d = A()
    fig, _ = figure("RECRUITMENT  |  SMALL MULTIPLES  |  12 LEAGUES",
                    "Non-European, diaspora and direct imports, league by league",
                    "Coral = non-European passport only, amber = dual nationals, steel dashed = signed from a club outside Europe. % of arrivals.",
                    SRC, None)
    for i, l in enumerate(TOP5 + NEXT7):
        ax = fig.add_axes((0.05 + (i % 4) * 0.235, 0.62 - (i // 4) * 0.245, 0.2, 0.17))
        s = d[d.league == l]
        ax.plot(*zip(*share_by(s.assign(x=s.ptype.eq("Non-European")), "x").items()), color=CORAL, lw=2)
        ax.plot(*zip(*share_by(s.assign(x=s.ptype.eq("Diaspora")), "x").items()), color=AMBER, lw=2)
        ax.plot(*zip(*share_by(s, "out_eu_club").items()), color=STEEL, lw=1.6, ls=(0, (3, 2)))
        ax.set_title(l, fontsize=11.5, color=INK if l in TOP5 else CORAL)
        ax.set_ylim(0, 60); ax.set_yticks([0, 20, 40, 60], ["0", "20", "40", "60%"], fontsize=8)
        ax.set_xticks([2011, 2018, 2025], ["11-12", "18-19", "25-26"], fontsize=8.5)
        tidy(ax)
    return fig


# ---------------------------------------------------------------- 2. where from

@chart(9, "source_region_of_clubs_outside_europe_over_time")
def t09():
    d = A()
    d = d[d.out_eu_club]
    fig, _ = figure("RECRUITMENT  |  SOURCE CLUBS  |  REGION",
                    "Signings from clubs outside Europe, by the club's region",
                    "Number of arrivals per season signed from a club outside Europe, split by the region of the selling club.",
                    SRC, None)
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax = fig.add_axes((0.06 + k * 0.47, 0.13, 0.41, 0.64))
        t = pd.crosstab(d[d.block == b].season, d[d.block == b].from_reg).reindex(columns=REGS).fillna(0)
        ax.stackplot(t.index, *[t[c] for c in REGS], colors=[REGC[c] for c in REGS], alpha=.9, lw=0, labels=REGS)
        ax.set_title(b, fontsize=15, color=BLOCKC[b])
        ss = list(t.index)[::2]; ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=9.5)
        ax.set_xlim(t.index.min(), t.index.max())
        ax.set_ylabel("arrivals", fontsize=11)
        if k == 0:
            ax.legend(loc="upper left", fontsize=10)
        tidy(ax)
    return fig


@chart(10, "top_source_countries_of_selling_clubs")
def t10():
    d = A()
    d = d[d.out_eu_club]
    t = pd.crosstab(d.from_country, d.block)
    t = t.assign(tot=t.sum(1)).sort_values("tot", ascending=False).head(30)[::-1]
    fig, ax = figure("RECRUITMENT  |  SOURCE CLUBS  |  COUNTRY",
                     "The 30 non-European countries whose clubs sell the most players",
                     "Arrivals 2011-12 to 2025-26 signed from a club in that country (any passport). Dark = Top 5, coral = Next 7.",
                     SRC, (0.17, 0.1, 0.77, 0.72))
    y = np.arange(len(t))
    ax.barh(y, t["Top 5"], color=INK, height=.72)
    ax.barh(y, t["Next 7"], left=t["Top 5"], color=CORAL, height=.72)
    for i, (c, r) in enumerate(t.iterrows()):
        ax.text(r.tot + 4, i, f"{int(r.tot)}  ({100 * r['Top 5'] / r.tot:.0f}% Top 5)", va="center", fontsize=9.5, color=MUTED)
    ax.set_yticks(y, t.index, fontsize=10)
    ax.set_xlabel("arrivals", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(11, "top_nationalities_non_european")
def t11():
    d = A()
    d = d[d.noneu]
    t = pd.crosstab(d.origin_country, d.ptype)[["Non-European", "Diaspora"]]
    t = t.assign(tot=t.sum(1)).sort_values("tot", ascending=False).head(35)[::-1]
    fig, ax = figure("RECRUITMENT  |  NATIONALITIES",
                     "The 35 most-signed non-European nationalities",
                     "Arrivals 2011-12 to 2025-26 into all 12 leagues. Coral = non-European passport only, amber = also holds a European passport.",
                     SRC, (0.17, 0.1, 0.77, 0.72))
    y = np.arange(len(t))
    ax.barh(y, t["Non-European"], color=CORAL, height=.72)
    ax.barh(y, t["Diaspora"], left=t["Non-European"], color=AMBER, height=.72)
    for i, (c, r) in enumerate(t.iterrows()):
        ax.text(r.tot + 8, i, f"{int(r.tot)}  ({100 * r.Diaspora / r.tot:.0f}% dual)", va="center", fontsize=9.5, color=MUTED)
    ax.set_yticks(y, t.index, fontsize=10)
    ax.set_xlabel("arrivals", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(12, "nationality_by_destination_league_heatmap")
def t12():
    d = A()
    ne = d[d.noneu]
    rows = ne.origin_country.value_counts().head(22).index
    t = 100 * pd.crosstab(ne.origin_country, ne.league).reindex(index=rows, columns=TOP5 + NEXT7).fillna(0) / d.groupby("league").size().reindex(TOP5 + NEXT7).values
    fig, ax = figure("RECRUITMENT  |  NATIONALITY X LEAGUE",
                     "Each league has its own non-European markets",
                     "Share of each league's 15-season arrivals holding that nationality (non-European or dual).",
                     SRC, (0.15, 0.1, 0.8, 0.6))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("f", [CANVAS, STEEL, INK])
    ax.imshow(t.values, cmap=cm, aspect="auto", vmax=np.percentile(t.values, 98))
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.values[i, j]
            if v >= .3:
                ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8.8, color="white" if v > 2.5 else INK)
    ax.set_xticks(range(t.shape[1]), t.columns, rotation=30, ha="left", fontsize=10)
    ax.set_yticks(range(t.shape[0]), t.index, fontsize=10)
    ax.axvline(4.5, color=CORAL, lw=2)
    ax.xaxis.tick_top(); ax.grid(False); ax.tick_params(length=0)
    return fig


@chart(13, "top_selling_clubs_outside_europe")
def t13():
    d = A()
    d = d[d.out_eu_club]
    g = d.groupby(["from_club", "from_country"]).agg(n=("player", "size"), t5=("block", lambda s: (s == "Top 5").sum())).sort_values("n", ascending=False).head(30)[::-1]
    fig, ax = figure("RECRUITMENT  |  SOURCE CLUBS",
                     "The 30 clubs outside Europe that sold the most players",
                     "Arrivals 2011-12 to 2025-26 signed from that club. Dark = to a Top 5 league, coral = to a Next 7 league.",
                     SRC, (0.22, 0.1, 0.72, 0.72))
    y = np.arange(len(g))
    ax.barh(y, g.t5, color=INK, height=.72)
    ax.barh(y, g.n - g.t5, left=g.t5, color=CORAL, height=.72)
    for i, r in enumerate(g.itertuples()):
        ax.text(r.n + .4, i, str(r.n), va="center", fontsize=9.5, color=MUTED)
    ax.set_yticks(y, [f"{c} ({k})" for c, k in g.index], fontsize=9.5)
    for t_, (c, k) in zip(ax.get_yticklabels(), g.index):
        t_.set_color(REGC.get(region_of(k), INK))
    ax.set_xlabel("arrivals", fontsize=12)
    tidy(ax, "x")
    return fig


def region_of(c):
    d = A()
    m = d.dropna(subset=["from_country"]).drop_duplicates("from_country").set_index("from_country").from_reg
    return m.get(c)


@chart(14, "region_trend_lines_signings_from_outside_europe")
def t14():
    d = A()
    d = d[d.out_eu_club]
    t = pd.crosstab(d.season, d.from_reg).reindex(columns=REGS).fillna(0)
    fig, ax = figure("RECRUITMENT  |  SOURCE REGIONS  |  TREND",
                     "Signings from clubs outside Europe, by region and season",
                     "Arrivals into all 12 leagues signed from clubs in each region outside Europe, per season.",
                     SRC, (0.07, 0.12, 0.78, 0.68))
    from fog import repel
    ye = repel(t.iloc[-1].values, 6)
    for (c, s), yy in zip(t.items(), ye):
        ax.plot(s.index, s.values, color=REGC[c], lw=2.8, marker="o", ms=5)
        ax.text(s.index[-1] + .3, yy, f"{c}  {int(s.values[-1])}", color=REGC[c], fontsize=11, weight="bold", va="center")
    seasons_axis(ax, d); ax.set_ylabel("arrivals", fontsize=12); ax.set_xlim(2010.6, 2025.4)
    tidy(ax)
    return fig


@chart(15, "country_trends_small_multiples")
def t15():
    d = A()
    d = d[d.out_eu_club]
    top = d.from_country.value_counts().head(12).index
    fig, _ = figure("RECRUITMENT  |  SOURCE COUNTRIES  |  TREND",
                    "The 12 biggest selling countries outside Europe, season by season",
                    "Arrivals into the 12 leagues signed from a club in that country. Dark = Top 5, coral = Next 7.",
                    SRC, None)
    for i, c in enumerate(top):
        ax = fig.add_axes((0.05 + (i % 4) * 0.235, 0.62 - (i // 4) * 0.245, 0.2, 0.17))
        s = d[d.from_country == c]
        t = pd.crosstab(s.season, s.block).reindex(range(2011, 2026)).fillna(0).reindex(columns=["Top 5", "Next 7"]).fillna(0)
        ax.bar(t.index, t["Top 5"], color=INK, width=.8)
        ax.bar(t.index, t["Next 7"], bottom=t["Top 5"], color=CORAL, width=.8)
        ax.set_title(f"{c}  ({len(s)})", fontsize=11.5, color=REGC.get(region_of(c), INK))
        ax.set_xticks([2011, 2018, 2025], ["11-12", "18-19", "25-26"], fontsize=8.5)
        ax.tick_params(axis="y", labelsize=8)
        tidy(ax)
    return fig


# ---------------------------------------------------------------- 3. diaspora

@chart(16, "diaspora_share_over_time")
def t16():
    d = A().assign(dia=lambda x: x.ptype.eq("Diaspora"))
    fig, ax = figure("RECRUITMENT  |  DIASPORA",
                     "Dual nationals: European and non-European passport",
                     "Share of all arrivals holding both a European and a non-European nationality, per season.",
                     "Note: nationalities, not birthplace; ancestry EU passports count too. " + SRC,
                     (0.07, 0.12, 0.83, 0.68))
    for b, c in BLOCKC.items():
        s = share_by(d[d.block == b], "dia")
        ax.plot(s.index, s.values, color=c, lw=3, marker="o", ms=6)
        endlabel(ax, s.index[-1], s.values[-1], f"{b}  {s.values[-1]:.1f}%", c)
    seasons_axis(ax, d); ax.set_ylabel("% of arrivals", fontsize=12); ax.set_xlim(2010.4, 2026.6); ax.set_ylim(bottom=0)
    tidy(ax)
    return fig


@chart(17, "diaspora_by_heritage_region_over_time")
def t17():
    d = A()
    d = d[d.ptype == "Diaspora"]
    t = pd.crosstab(d.season, d.origin_region).reindex(columns=REGS).fillna(0)
    fig, ax = figure("RECRUITMENT  |  DIASPORA  |  HERITAGE",
                     "Dual-national arrivals by the region of their non-European passport",
                     "Arrivals into all 12 leagues holding a European and a non-European passport, per season.",
                     "Note: most South American dual nationals hold an ancestry EU passport rather than a migration background. " + SRC,
                     (0.07, 0.12, 0.78, 0.68))
    ax.stackplot(t.index, *[t[c] for c in REGS], colors=[REGC[c] for c in REGS], alpha=.9, lw=0)
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=REGC[c]) for c in REGS], [f"{c}  ({int(t[c].iloc[0])} to {int(t[c].iloc[-1])})" for c in REGS],
              loc="upper left", fontsize=10.5, ncol=2)
    seasons_axis(ax, d); ax.set_xlim(2011, 2025); ax.set_ylabel("arrivals", fontsize=12); ax.set_ylim(0, t.sum(1).max() * 1.3)
    tidy(ax)
    return fig


@chart(18, "diaspora_passport_pairs_heatmap")
def t18():
    d = A()
    d = d[d.ptype == "Diaspora"].copy()
    d["eu"] = np.where(d.nat1_reg == "Europe", d.nat1, d.nat2)
    rows = d.origin_country.value_counts().head(22).index
    cols = d.eu.value_counts().head(10).index
    t = pd.crosstab(d.origin_country, d.eu).reindex(index=rows, columns=cols).fillna(0)
    fig, ax = figure("RECRUITMENT  |  DIASPORA  |  PASSPORT PAIRS",
                     "Which two passports the dual-national arrivals hold",
                     "Arrivals 2011-12 to 2025-26 into all 12 leagues. Rows = non-European passport, columns = European passport.",
                     SRC, (0.15, 0.08, 0.8, 0.7))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("f", [CANVAS, AMBER, CORAL])
    ax.imshow(t.values, cmap=cm, aspect="auto")
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = int(t.values[i, j])
            if v:
                ax.text(j, i, v, ha="center", va="center", fontsize=9.5, color="white" if v > t.values.max() * .6 else INK, weight="bold")
    ax.set_xticks(range(len(cols)), cols, fontsize=11); ax.set_yticks(range(len(rows)), rows, fontsize=10.5)
    ax.xaxis.tick_top(); ax.grid(False); ax.tick_params(length=0)
    return fig


@chart(19, "diaspora_signed_from_where")
def t19():
    d = A()
    d = d[d.ptype == "Diaspora"]
    t = 100 * pd.crosstab(d.league, d.from_block, normalize="index").reindex(TOP5 + NEXT7)[["Top 5 country", "Next 7 country", "Other"]]
    fig, ax = figure("RECRUITMENT  |  DIASPORA  |  SELLING CLUBS",
                     "Dual nationals are mostly found inside Europe's own leagues",
                     "Dual-national arrivals per league, split by the country of the selling club.",
                     "Note: 'Other' = rest of Europe plus clubs outside Europe. " + SRC, (0.2, 0.12, 0.74, 0.68))
    y = np.arange(len(t))[::-1]
    left = np.zeros(len(t))
    for c, col in zip(t.columns, [INK, CORAL, "#A9B4BA"]):
        ax.barh(y, t[c], left=left, color=col, height=.7, label=c)
        for yi, l, v in zip(y, left, t[c]):
            if v > 7:
                ax.text(l + v / 2, yi, f"{v:.0f}%", ha="center", va="center", color="white" if col != "#A9B4BA" else INK, fontsize=10, weight="bold")
        left += t[c].values
    ax.set_yticks(y, t.index, fontsize=11); ax.set_xlim(0, 100)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.0), ncol=3, fontsize=11)
    tidy(ax, "x")
    return fig


# ---------------------------------------------------------------- 4. money, age, position, pipeline

@chart(20, "fee_share_spent_on_non_european_players")
def t20():
    d = A()
    d = d.assign(cat=np.select([d.direct, d.via_eu, d.ptype.eq("Diaspora")], ["Non-European, from outside Europe", "Non-European, via Europe", "Diaspora"], "European"))
    fig, _ = figure("RECRUITMENT  |  MONEY",
                    "Where the transfer fees go",
                    "Share of each season's total fees paid (permanent + loan fees), by type of player and route.",
                    "Note: undisclosed fees count as zero, so fee shares lean on the bigger, published deals. " + SRC, None)
    cats = ["Non-European, from outside Europe", "Non-European, via Europe", "Diaspora", "European"]
    cols = [CORAL, "#E8A487", AMBER, "#A9B4BA"]
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax = fig.add_axes((0.06 + k * 0.47, 0.13, 0.41, 0.64))
        s = d[d.block == b]
        t = s.pivot_table(index="season", columns="cat", values="fee_eur", aggfunc="sum").reindex(columns=cats).fillna(0)
        t = 100 * t.div(t.sum(1), axis=0)
        ax.stackplot(t.index, *[t[c] for c in cats], colors=cols, lw=0, alpha=.95, labels=cats)
        ax.set_title(b, fontsize=15, color=BLOCKC[b]); ax.set_ylim(0, 100); ax.set_xlim(2011, 2025)
        ss = list(t.index)[::2]; ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=9.5)
        ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
        if k == 1:
            ax.legend(loc="upper left", fontsize=9.5, framealpha=.85, frameon=True, edgecolor=HAIR, facecolor=CANVAS)
        tidy(ax)
    return fig


@chart(21, "median_fee_by_route")
def t21():
    d = A()
    d = d[d.fee_eur > 0]
    d = d.assign(cat=np.select([d.direct, d.via_eu, d.ptype.eq("Diaspora")], ["From outside Europe", "Non-European via Europe", "Diaspora"], "European"))
    g = d.groupby(["block", "cat"]).fee_eur.agg(["median", "count"]).reset_index()
    cats = ["From outside Europe", "Non-European via Europe", "Diaspora", "European"]
    fig, ax = figure("RECRUITMENT  |  MONEY  |  PRICE PER PLAYER",
                     "What a paid transfer costs, by route",
                     "Median published fee (EUR million) for arrivals with a paid fee, 2011-12 to 2025-26.",
                     SRC, (0.1, 0.12, 0.84, 0.66))
    x = np.arange(len(cats))
    for k, b in enumerate(["Top 5", "Next 7"]):
        s = g[g.block == b].set_index("cat").reindex(cats)
        ax.bar(x + (k - .5) * .38, s["median"] / 1e6, width=.36, color=BLOCKC[b], label=b)
        for xi, v, n in zip(x, s["median"] / 1e6, s["count"]):
            ax.text(xi + (k - .5) * .38, v + .1, f"€{v:.1f}M\nn={int(n)}", ha="center", fontsize=10, color=BLOCKC[b])
    ax.set_xticks(x, cats, fontsize=12, weight="bold"); ax.set_ylabel("EUR million", fontsize=12)
    ax.legend(fontsize=12)
    tidy(ax)
    return fig


@chart(22, "age_at_arrival_by_route")
def t22():
    d = A().dropna(subset=["age"])
    d = d.assign(cat=np.select([d.direct, d.via_eu, d.ptype.eq("Diaspora")], ["From outside Europe", "Non-European via Europe", "Diaspora"], "European"))
    cats = ["From outside Europe", "Non-European via Europe", "Diaspora", "European"]
    fig, ax = figure("RECRUITMENT  |  AGE",
                     "How old players are when they arrive, by route",
                     "Age at arrival, 2011-12 to 2025-26. Box = interquartile range, line = median, whiskers = 10th to 90th percentile.",
                     SRC, (0.2, 0.12, 0.74, 0.66))
    pos = 0
    ticks, labs = [], []
    for c in cats:
        for b in ["Top 5", "Next 7"]:
            a = d[(d.cat == c) & (d.block == b)].age
            q10, q1, m, q3, q90 = np.percentile(a, [10, 25, 50, 75, 90])
            ax.plot([q10, q90], [pos, pos], color=BLOCKC[b], lw=1.2)
            ax.add_patch(Rectangle((q1, pos - .3), q3 - q1, .6, color=BLOCKC[b], alpha=.75 if b == "Top 5" else .85, lw=0))
            ax.plot([m, m], [pos - .3, pos + .3], color="white", lw=2.5)
            ax.text(q90 + .3, pos, f"median {m:.0f}", va="center", fontsize=10, color=MUTED)
            ticks.append(pos); labs.append(f"{c}  |  {b}")
            pos += 1
        pos += .6
    ax.set_yticks(ticks, labs, fontsize=10.5); ax.invert_yaxis(); ax.set_xlabel("Age", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(23, "position_mix_by_route")
def t23():
    d = A()
    d = d.assign(cat=np.select([d.direct, d.via_eu, d.ptype.eq("Diaspora")], ["From outside Europe", "Non-European via Europe", "Diaspora"], "European"))
    cats = ["From outside Europe", "Non-European via Europe", "Diaspora", "European"]
    t = 100 * pd.crosstab(d.cat, d.pos3, normalize="index").reindex(index=cats, columns=["GK", "Defence", "Midfield", "Attack"])
    fig, ax = figure("RECRUITMENT  |  POSITIONS",
                     "Which positions each route fills",
                     "Position of arrivals 2011-12 to 2025-26, all 12 leagues, row %.",
                     SRC, (0.2, 0.15, 0.74, 0.62))
    y = np.arange(len(t))[::-1]
    left = np.zeros(len(t))
    for c, col in zip(t.columns, ["#2E3B43", STEEL, SAGE, CORAL]):
        ax.barh(y, t[c], left=left, color=col, height=.65, label=c)
        for yi, l, v in zip(y, left, t[c]):
            ax.text(l + v / 2, yi, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=12, weight="bold")
        left += t[c].values
    ax.set_yticks(y, t.index, fontsize=12, weight="bold"); ax.set_xlim(0, 100)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.0), ncol=4, fontsize=12)
    tidy(ax, "x")
    return fig


@chart(24, "loan_share_by_route")
def t24():
    d = A()
    d = d.assign(cat=np.select([d.direct, d.via_eu, d.ptype.eq("Diaspora")], ["From outside Europe", "Non-European via Europe", "Diaspora"], "European"))
    g = 100 * d.groupby(["cat", "block"]).is_loan.mean().unstack().reindex(["From outside Europe", "Non-European via Europe", "Diaspora", "European"])
    fig, ax = figure("RECRUITMENT  |  LOANS",
                     "How often each route is a loan",
                     "Share of arrivals that were loans (with or without a loan fee), 2011-12 to 2025-26.",
                     SRC, (0.1, 0.12, 0.84, 0.66))
    x = np.arange(len(g))
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax.bar(x + (k - .5) * .38, g[b], width=.36, color=BLOCKC[b], label=b)
        for xi, v in zip(x, g[b]):
            ax.text(xi + (k - .5) * .38, v + .5, f"{v:.0f}%", ha="center", fontsize=11, color=BLOCKC[b], weight="bold")
    ax.set_xticks(x, g.index, fontsize=12, weight="bold"); ax.set_ylabel("% loans", fontsize=12); ax.legend(fontsize=12)
    tidy(ax)
    return fig


@chart(25, "next7_as_stepping_stone_for_top5")
def t25():
    d = A()
    t5 = d[(d.block == "Top 5") & d.ptype.eq("Non-European")]
    t5 = t5.assign(route=np.select([t5.out_eu_club, t5.from_country.isin(NEXT7_COUNTRIES), t5.from_country.isin(TOP5_COUNTRIES)],
                                   ["Direct from outside Europe", "Via a Next 7 country", "Via another Top 5 country"], "Via another European country"))
    cats = ["Direct from outside Europe", "Via a Next 7 country", "Via another Top 5 country", "Via another European country"]
    t = 100 * pd.crosstab(t5.season, t5.route, normalize="index").reindex(columns=cats).fillna(0)
    fig, ax = figure("RECRUITMENT  |  STEPPING STONES",
                     "How Top 5 clubs get their non-European players",
                     "Top 5 arrivals with a non-European passport only, by the country of the selling club, % per season.",
                     "Note: selling-club country used as a proxy for league; a Dutch second-tier club counts as 'Next 7 country'. " + SRC,
                     (0.07, 0.12, 0.72, 0.68))
    cols = [CORAL, AMBER, INK, "#A9B4BA"]
    ax.stackplot(t.index, *[t[c] for c in cats], colors=cols, lw=0, alpha=.92)
    y = 0
    for c, col in zip(cats, cols):
        v = t[c].iloc[-1]
        ax.text(t.index[-1] + .2, y + v / 2, f"{c}  {v:.0f}%", color=col if col != "#A9B4BA" else MUTED, fontsize=11, weight="bold", va="center")
        y += v
    seasons_axis(ax, d); ax.set_xlim(2011, 2025); ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    tidy(ax)
    return fig


@chart(26, "next7_sales_to_top5_by_passport")
def t26():
    d = A()
    s = d[(d.block == "Top 5") & d.from_country.isin(NEXT7_COUNTRIES)]
    t = 100 * pd.crosstab(s.season, s.ptype, normalize="index").reindex(columns=["Non-European", "Diaspora", "European"]).fillna(0)
    fig, ax = figure("RECRUITMENT  |  NEXT 7 TO TOP 5",
                     "Who the Top 5 buys from the Next 7 countries",
                     "Top 5 arrivals signed from clubs in the Netherlands, Portugal, Belgium, Türkiye, Austria, Denmark or Scotland, by passport type.",
                     SRC, (0.07, 0.12, 0.76, 0.68))
    ax.stackplot(t.index, *[t[c] for c in t.columns], colors=[TYPEC[c] for c in t.columns], lw=0, alpha=.92)
    y = 0
    for c in t.columns:
        v = t[c].iloc[-1]
        ax.text(t.index[-1] + .2, y + v / 2, f"{c}  {v:.0f}%", color=TYPEC[c] if c != "European" else MUTED, fontsize=11.5, weight="bold", va="center")
        y += v
    seasons_axis(ax, d); ax.set_xlim(2011, 2025); ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    tidy(ax)
    return fig


@chart(27, "top_clubs_direct_imports")
def t27():
    d = A()
    g = d[d.out_eu_club].groupby(["club", "league"]).size().sort_values(ascending=False).head(30)[::-1]
    fig, ax = figure("RECRUITMENT  |  BUYING CLUBS",
                     "The 30 clubs that signed most players straight from outside Europe",
                     "Arrivals 2011-12 to 2025-26 whose previous club was outside Europe. Dark = Top 5 club, coral = Next 7 club.",
                     SRC, (0.24, 0.1, 0.7, 0.72))
    y = np.arange(len(g))
    ax.barh(y, g.values, color=[INK if l in TOP5 else CORAL for _, l in g.index], height=.72)
    for i, v in enumerate(g.values):
        ax.text(v + .4, i, str(v), va="center", fontsize=9.5, color=MUTED)
    ax.set_yticks(y, [f"{c} ({l})" for c, l in g.index], fontsize=9.5)
    ax.set_xlabel("arrivals", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(28, "spend_from_clubs_outside_europe")
def t28():
    d = A()
    d = d[d.out_eu_club & d.fee_eur.gt(0)]
    t = d.pivot_table(index="season", columns="from_reg", values="fee_eur", aggfunc="sum").reindex(columns=REGS).fillna(0) / 1e6
    fig, ax = figure("RECRUITMENT  |  MONEY  |  TO CLUBS OUTSIDE EUROPE",
                     "Fees paid to clubs outside Europe, by region",
                     "Published fees (EUR million) paid by the 12 leagues' clubs to selling clubs outside Europe, per season.",
                     "Note: undisclosed fees are missing. " + SRC, (0.07, 0.12, 0.76, 0.68))
    ax.stackplot(t.index, *[t[c] for c in REGS], colors=[REGC[c] for c in REGS], lw=0, alpha=.92, labels=REGS)
    ax.legend(loc="upper left", fontsize=10.5)
    seasons_axis(ax, d); ax.set_xlim(2011, 2025); ax.set_ylabel("EUR million", fontsize=12)
    tidy(ax)
    return fig


@chart(29, "africa_direct_vs_via_europe_by_country")
def t29():
    d = A()
    d = d[d.ptype.eq("Non-European") & d.origin_region.isin(["Sub-Saharan Africa", "North Africa / Middle East", "South America", "Asia & Oceania", "North & Central America"])]
    cs = d.origin_country.value_counts().head(25).index
    g = 100 * d[d.origin_country.isin(cs)].groupby("origin_country").out_eu_club.mean().sort_values()
    n = d.origin_country.value_counts()
    fig, ax = figure("RECRUITMENT  |  NATIONALITIES  |  ROUTE",
                     "For which nationalities the move comes straight from home",
                     "Non-European-passport arrivals (no European passport): share signed directly from a club outside Europe, 25 biggest nationalities.",
                     SRC, (0.17, 0.1, 0.77, 0.72))
    y = np.arange(len(g))
    regmap = d.drop_duplicates("origin_country").set_index("origin_country").origin_region
    ax.barh(y, g.values, color=[REGC[regmap[c]] for c in g.index], height=.72)
    for i, (c, v) in enumerate(g.items()):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=10, color=MUTED)
    ax.set_yticks(y, [f"{c}  ({n[c]})" for c in g.index], fontsize=10)
    ax.set_xlim(0, 100); ax.set_xlabel("% signed from a club outside Europe", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(30, "scorecard_by_league")
def t30():
    d = A()
    rows = {}
    for l in TOP5 + NEXT7:
        s = d[d.league == l]
        early, late = s[s.season <= 2013], s[s.season >= 2023]
        rows[l] = [len(s), 100 * s.noneu.mean(), 100 * early.noneu.mean(), 100 * late.noneu.mean(),
                   100 * s.out_eu_club.mean(), 100 * s.ptype.eq("Diaspora").mean(),
                   s[s.noneu].origin_country.value_counts().index[0], s[s.out_eu_club].from_country.value_counts().index[0]]
    t = pd.DataFrame(rows, index=["Arrivals", "Non-EU %", "2011-14 %", "2023-26 %", "Ex-non-EU club %", "Dual %",
                                  "Top nationality", "Top source country"]).T
    fig, ax = figure("RECRUITMENT  |  SCORECARD",
                     "Twelve leagues, fifteen seasons, one table",
                     "All arrivals 2011-12 to 2025-26. 'Top nationality' and 'top source country' among non-European arrivals and outside-Europe sellers.",
                     SRC, (0.05, 0.08, 0.9, 0.72))
    ax.axis("off")
    cols = list(t.columns)
    xs = np.linspace(0.16, 0.95, len(cols))
    ax.text(0, 1.0, "League", weight="bold", fontsize=12, transform=ax.transAxes)
    for x, c in zip(xs, cols):
        ax.text(x, 1.0, c, weight="bold", fontsize=11, ha="center", transform=ax.transAxes)
    for i, (l, r) in enumerate(t.iterrows()):
        y = .92 - i * .075
        if i % 2 == 0:
            ax.add_patch(Rectangle((-.01, y - .03), 1.02, .07, transform=ax.transAxes, color=PAINT, lw=0))
        ax.text(0, y, l, fontsize=12, weight="bold", color=INK if l in TOP5 else CORAL, transform=ax.transAxes, va="center")
        for x, c in zip(xs, cols):
            v = r[c]
            txt = f"{v:,.0f}" if c == "Arrivals" else (f"{v:.1f}" if isinstance(v, float) else str(v))
            col = INK
            if c == "2023-26 %":
                col = CORAL if r["2023-26 %"] > r["2011-14 %"] else STEEL
            ax.text(x, y, txt, ha="center", va="center", fontsize=11.5, color=col, transform=ax.transAxes,
                    weight="bold" if c == "2023-26 %" else "normal")
    return fig


@chart(31, "position_mix_by_origin_region")
def t31():
    d = A()
    d = d.assign(grp=np.where(d.ptype == "European", "European passport only", d.origin_region))
    order = ["European passport only"] + REGS
    t = 100 * pd.crosstab(d.grp, d.pos3, normalize="index").reindex(index=order, columns=["GK", "Defence", "Midfield", "Attack"])
    n = d.grp.value_counts()
    fig, ax = figure("RECRUITMENT  |  POSITIONS  |  BY ORIGIN",
                     "Which positions arrivals fill, by the region of their non-European passport",
                     "Position of arrivals 2011-12 to 2025-26, all 12 leagues, row %. Non-European and dual nationals grouped by non-European passport.",
                     SRC, (0.22, 0.12, 0.72, 0.64))
    y = np.arange(len(t))[::-1]
    left = np.zeros(len(t))
    for c, col in zip(t.columns, ["#2E3B43", STEEL, SAGE, CORAL]):
        ax.barh(y, t[c], left=left, color=col, height=.68, label=c)
        for yi, l, v in zip(y, left, t[c]):
            if v >= 3:
                ax.text(l + v / 2, yi, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=11, weight="bold")
        left += t[c].values
    ax.set_yticks(y, [f"{g}  ({n[g]:,})" for g in t.index], fontsize=11)
    ax.set_xlim(0, 100)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.0), ncol=4, fontsize=12)
    tidy(ax, "x")
    return fig


@chart(32, "gk_and_attack_share_by_nationality")
def t32():
    d = A()
    d = d.assign(grp=np.where(d.ptype == "European", "European passport only", d.origin_country))
    vc = d.grp.value_counts()
    cs = [c for c in vc.index if vc[c] >= 150]
    g = d[d.grp.isin(cs)].groupby("grp").pos3.agg(gk=lambda s: 100 * (s == "GK").mean(), att=lambda s: 100 * (s == "Attack").mean())
    g["n"] = vc[g.index]
    fig, ax = figure("RECRUITMENT  |  POSITIONS  |  BY NATIONALITY",
                     "Goalkeepers against attackers, nationality by nationality",
                     "Arrivals 2011-12 to 2025-26 with 150+ moves. x = % attackers (wingers and strikers), y = % goalkeepers. Size = arrivals.",
                     SRC, (0.08, 0.13, 0.86, 0.66))
    regmap = d.drop_duplicates("origin_country").set_index("origin_country").origin_region
    cols = [REGC.get(regmap.get(c), "#A9B4BA") if c != "European passport only" else INK for c in g.index]
    ax.scatter(g.att, g.gk, s=np.sqrt(g.n) * 12, c=cols, alpha=.8, edgecolor=CANVAS)
    from adjustText import adjust_text
    adjust_text([ax.text(r.att, r.gk, c, fontsize=10) for c, r in g.iterrows()], ax=ax,
                arrowprops=dict(arrowstyle="-", color=MUTED2, lw=.6))
    ax.set_xlabel("% attackers", fontsize=12); ax.set_ylabel("% goalkeepers", fontsize=12)
    return fig


if __name__ == "__main__":
    only = {int(a) for a in sys.argv[1:]}
    todo = [(n, r) for n, r in sorted(REG) if not only or n in only]
    print(sum(r() for _, r in todo), "of", len(todo), "saved to", OUT)
