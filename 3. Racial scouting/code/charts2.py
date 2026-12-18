"""Charts T33 to T75: extended set for the longread."""
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import charts as C
from charts import (chart, A, figure, SRC, TOP5, NEXT7, NEXT7_COUNTRIES, TOP5_COUNTRIES, REGC, REGS, TYPEC, BLOCKC,
                    CANVAS, INK, MUTED, MUTED2, HAIR, CORAL, STEEL, AMBER, SAGE, PLUM, PAINT, lbl, tidy, seasons_axis,
                    share_by, endlabel, region_of)

POS8 = ["GK", "CB", "FB", "DM", "CM", "AM", "Winger", "Striker"]
P8 = {"Goalkeeper": "GK", "Centre-Back": "CB", "Defender": "CB", "Left-Back": "FB", "Right-Back": "FB",
      "Defensive Midfield": "DM", "Central Midfield": "CM", "Midfielder": "CM", "Attacking Midfield": "AM",
      "Left Midfield": "Winger", "Right Midfield": "Winger", "Left Winger": "Winger", "Right Winger": "Winger",
      "Second Striker": "Striker", "Centre-Forward": "Striker", "Striker": "Striker"}
GRP = ["European"] + REGS
GRPC = {"European": "#A9B4BA", **REGC}
LEAGC = dict(zip(TOP5, [INK, STEEL, SAGE, AMBER, CORAL])) | dict(zip(NEXT7, [CORAL, SAGE, AMBER, STEEL, PLUM, "#6FA3B8", INK]))


def B():
    d = A().copy()
    d["pos8"] = d.position.map(P8)
    d["grp"] = np.where(d.ptype == "European", "European", d.origin_region)
    d["paid"] = d.fee_eur > 0
    return d


def lines(ax, series, colors, fmt="{:.0f}%", gap=None):
    from fog import repel
    last = [s.values[-1] for s in series.values()]
    ys = repel(last, gap) if gap else last
    for (k, s), y in zip(series.items(), ys):
        ax.plot(s.index, s.values, color=colors[k], lw=2.6, marker="o", ms=4.5)
        ax.text(s.index[-1] + .3, y, f"{k}  {fmt.format(s.values[-1])}", color=colors[k], fontsize=10.5, weight="bold", va="center")


def mult(fig, items, draw, ncol=4, nrow=3, top=0.79, h=0.2, w=0.2):
    axes = []
    for i, it in enumerate(items):
        ax = fig.add_axes((0.05 + (i % ncol) * (0.92 / ncol), top - (i // ncol + 1) * (0.68 / nrow) + 0.04, w, h - 0.06))
        draw(ax, it)
        tidy(ax)
        axes.append(ax)
    return axes


def xticks3(ax):
    ax.set_xticks([2011, 2018, 2025], ["11-12", "18-19", "25-26"], fontsize=8.5)


# ---------------------------------------------------------------- big picture, extended

@chart(33, "unique_players_trend")
def t33():
    d = B().drop_duplicates(["player_id", "season", "block"])
    fig, ax = figure("RECRUITMENT  |  UNIQUE PLAYERS",
                     "The same trend counted as players, not moves",
                     "Unique players arriving per season (a player counted once per season and block), share with a non-European passport.",
                     SRC, (0.07, 0.12, 0.83, 0.68))
    for b, c in BLOCKC.items():
        s = share_by(d[d.block == b], "noneu")
        ax.plot(s.index, s.values, color=c, lw=3, marker="o", ms=6)
        endlabel(ax, s.index[-1], s.values[-1], f"{b}  {s.values[-1]:.0f}%", c)
    seasons_axis(ax, d); ax.set_ylabel("% of unique players", fontsize=12); ax.set_xlim(2010.4, 2026.6)
    tidy(ax)
    return fig


@chart(34, "arrival_counts_by_type")
def t34():
    d = B()
    fig, _ = figure("RECRUITMENT  |  VOLUME",
                    "How many players arrive each season, by passport type",
                    "Number of arrivals per season. Coral = non-European passport only, amber = dual nationals, grey = European passport only.",
                    "Note: the 2020-21 dip in the Top 5 is the Covid window. " + SRC, None)
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax = fig.add_axes((0.06 + k * 0.47, 0.13, 0.41, 0.64))
        t = pd.crosstab(d[d.block == b].season, d[d.block == b].ptype)[["Non-European", "Diaspora", "European"]]
        bot = np.zeros(len(t))
        for c in t.columns:
            ax.bar(t.index, t[c], bottom=bot, color=TYPEC[c], width=.8)
            bot += t[c].values
        ax.set_title(b, fontsize=15, color=BLOCKC[b])
        ss = list(t.index)[::2]; ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=9.5)
        tidy(ax)
    return fig


def league_lines(leagues, num_title, eyebrow):
    d = B()
    fig, ax = figure(eyebrow, num_title,
                     "Share of each league's arrivals with a non-European passport (non-European only + dual), three-season rolling mean.",
                     SRC, (0.07, 0.12, 0.76, 0.68))
    ser = {l: share_by(d[d.league == l], "noneu").rolling(3, min_periods=1).mean() for l in leagues}
    lines(ax, ser, LEAGC, gap=2.2)
    seasons_axis(ax, d); ax.set_ylabel("% of arrivals", fontsize=12); ax.set_xlim(2010.6, 2025.4)
    return fig


@chart(35, "top5_league_lines")
def t35():
    return league_lines(TOP5, "Non-European-passport share in each Top 5 league", "RECRUITMENT  |  TOP 5  |  LEAGUE TRENDS")


@chart(36, "next7_league_lines")
def t36():
    return league_lines(NEXT7, "Non-European-passport share in each next 7 league", "RECRUITMENT  |  NEXT 7  |  LEAGUE TRENDS")


@chart(37, "premier_league_brexit")
def t37():
    d = B()
    d = d.assign(pl=np.where(d.league == "Premier League", "Premier League", "Other Top 5"))
    d = d[d.block == "Top 5"]
    fig, _ = figure("RECRUITMENT  |  PREMIER LEAGUE  |  BREXIT",
                    "The Premier League before and after Brexit",
                    "Left: share of arrivals signed from a club outside Europe. Right: share with a non-European passport only. Dashed line = January 2021.",
                    "Note: UK points-based system for players from January 2021. " + SRC, None)
    for k, (col, ttl) in enumerate([("out_eu_club", "Signed from outside Europe"), ("x", "Non-European passport only")]):
        ax = fig.add_axes((0.06 + k * 0.47, 0.13, 0.41, 0.62))
        dd = d.assign(x=d.ptype.eq("Non-European"))
        for g, c in [("Premier League", CORAL), ("Other Top 5", INK)]:
            s = share_by(dd[dd.pl == g], col)
            ax.plot(s.index, s.values, color=c, lw=2.6, marker="o", ms=5, label=g)
        ax.axvline(2020.5, color=MUTED2, ls=(0, (4, 3)))
        ax.set_title(ttl, fontsize=13)
        ss = list(range(2011, 2026, 2)); ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=9.5)
        ax.set_ylim(bottom=0)
        if k == 0:
            ax.legend(fontsize=11)
        tidy(ax)
    return fig


def club_rank(block):
    d = B()
    d = d[d.block == block]
    g = d.groupby(["club", "league"]).agg(n=("noneu", "size"), s=("noneu", "mean"))
    g = g[g.n >= 60].sort_values("s").tail(30)
    fig, ax = figure(f"RECRUITMENT  |  CLUBS  |  {block.upper()}",
                     f"The {block} clubs with the highest non-European-passport share",
                     "Clubs with 60+ arrivals over 15 seasons. Coral = non-European passport only, amber = dual nationals.",
                     SRC, (0.25, 0.1, 0.69, 0.72))
    ne = d.groupby(["club", "league"]).ptype.apply(lambda s: 100 * (s == "Non-European").mean()).reindex(g.index)
    y = np.arange(len(g))
    ax.barh(y, ne, color=CORAL, height=.72)
    ax.barh(y, 100 * g.s - ne, left=ne, color=AMBER, height=.72)
    for i, (k, r) in enumerate(g.iterrows()):
        ax.text(100 * r.s + .8, i, f"{100 * r.s:.0f}%  (n={int(r.n)})", va="center", fontsize=9.5, color=MUTED)
    ax.set_yticks(y, [f"{c} ({l})" for c, l in g.index], fontsize=9.5)
    ax.set_xlim(0, 100); ax.set_xlabel("% of arrivals", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(38, "club_ranking_top5_non_european_share")
def t38():
    return club_rank("Top 5")


@chart(39, "club_ranking_next7_non_european_share")
def t39():
    return club_rank("Next 7")


@chart(40, "club_spread_by_league")
def t40():
    d = B()
    g = d.groupby(["league", "club"]).agg(n=("noneu", "size"), s=("noneu", "mean")).reset_index()
    g = g[g.n >= 30]
    order = g.groupby("league").s.median().sort_values().index
    fig, ax = figure("RECRUITMENT  |  CLUBS  |  SPREAD",
                     "How much clubs differ inside the same league",
                     "Each dot = one club (30+ arrivals over 15 seasons), share of arrivals with a non-European passport. Box = interquartile range.",
                     SRC, (0.2, 0.12, 0.74, 0.68))
    rng = np.random.default_rng(3)
    for i, l in enumerate(order):
        x = 100 * g[g.league == l].s.values
        q1, m, q3 = np.percentile(x, [25, 50, 75])
        ax.add_patch(Rectangle((q1, i - .3), q3 - q1, .6, color=INK if l in TOP5 else CORAL, alpha=.25, lw=0))
        ax.plot([m, m], [i - .3, i + .3], color=INK if l in TOP5 else CORAL, lw=2.5)
        ax.scatter(x, i + rng.uniform(-.2, .2, len(x)), s=18, color=INK if l in TOP5 else CORAL, alpha=.7, lw=0)
    ax.set_yticks(range(len(order)), order, fontsize=11)
    ax.set_xlim(0, 100); ax.set_xlabel("% non-European passport", fontsize=12)
    tidy(ax, "x")
    return fig


# ---------------------------------------------------------------- origin, extended

@chart(41, "origin_region_over_time")
def t41():
    d = B()
    d = d[d.noneu]
    fig, _ = figure("RECRUITMENT  |  ORIGIN  |  REGION",
                    "Non-European and dual-national arrivals by region of origin",
                    "Arrivals per season holding a non-European passport, grouped by the region of that passport.",
                    SRC, None)
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax = fig.add_axes((0.06 + k * 0.47, 0.13, 0.41, 0.64))
        t = pd.crosstab(d[d.block == b].season, d[d.block == b].origin_region).reindex(columns=REGS).fillna(0)
        ax.stackplot(t.index, *[t[c] for c in REGS], colors=[REGC[c] for c in REGS], lw=0, alpha=.92, labels=REGS)
        ax.set_title(b, fontsize=15, color=BLOCKC[b]); ax.set_xlim(2011, 2025)
        ss = list(t.index)[::2]; ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=9.5)
        ax.set_ylim(0, t.sum(1).max() * 1.35)
        if k == 0:
            ax.legend(loc="upper left", fontsize=9.5, ncol=2)
        tidy(ax)
    return fig


def nat_trends(region, title, n=12):
    d = B()
    d = d[d.noneu & (d.origin_region == region)]
    top = d.origin_country.value_counts().head(n).index
    fig, _ = figure(f"RECRUITMENT  |  NATIONALITIES  |  {region.upper()}", title,
                    "Arrivals per season holding that nationality. Coral = non-European passport only, amber = also a European passport.",
                    SRC, None)

    def draw(ax, c):
        s = d[d.origin_country == c]
        t = pd.crosstab(s.season, s.ptype).reindex(range(2011, 2026)).fillna(0).reindex(columns=["Non-European", "Diaspora"]).fillna(0)
        ax.bar(t.index, t["Non-European"], color=CORAL, width=.8)
        ax.bar(t.index, t["Diaspora"], bottom=t["Non-European"], color=AMBER, width=.8)
        ax.set_title(f"{c}  ({len(s)})", fontsize=11.5)
        xticks3(ax); ax.tick_params(axis="y", labelsize=8)
    mult(fig, top, draw, nrow=int(np.ceil(len(top) / 4)))
    return fig


@chart(42, "ssa_nationality_trends")
def t42():
    return nat_trends("Sub-Saharan Africa", "The 12 biggest Sub-Saharan African nationalities")


@chart(43, "south_america_nationality_trends")
def t43():
    return nat_trends("South America", "The South American nationalities, season by season", n=8)


@chart(44, "mena_nationality_trends")
def t44():
    return nat_trends("North Africa / Middle East", "North African and Middle Eastern nationalities, season by season", n=8)


@chart(45, "asia_north_america_nationality_trends")
def t45():
    d = B()
    d = d[d.noneu & d.origin_region.isin(["Asia & Oceania", "North & Central America"])]
    top = d.origin_country.value_counts().head(8).index
    fig, _ = figure("RECRUITMENT  |  NATIONALITIES  |  ASIA, OCEANIA, NORTH AMERICA",
                    "Asian, Oceanian and North American nationalities",
                    "Arrivals per season holding that nationality. Coral = non-European passport only, amber = also a European passport.",
                    SRC, None)

    def draw(ax, c):
        s = d[d.origin_country == c]
        t = pd.crosstab(s.season, s.ptype).reindex(range(2011, 2026)).fillna(0).reindex(columns=["Non-European", "Diaspora"]).fillna(0)
        ax.bar(t.index, t["Non-European"], color=CORAL, width=.8)
        ax.bar(t.index, t["Diaspora"], bottom=t["Non-European"], color=AMBER, width=.8)
        ax.set_title(f"{c}  ({len(s)})", fontsize=11.5, color=REGC[region_of(c)] if region_of(c) in REGC else INK)
        xticks3(ax); ax.tick_params(axis="y", labelsize=8)
    mult(fig, top, draw, nrow=2)
    return fig


@chart(46, "caribbean_nationality_trends")
def t46():
    return nat_trends("Caribbean", "Caribbean nationalities, season by season", n=8)


@chart(47, "origin_region_by_league_heatmap")
def t47():
    d = B()
    t = 100 * pd.crosstab(d.league, d.grp, normalize="index").reindex(index=TOP5 + NEXT7, columns=GRP)
    fig, ax = figure("RECRUITMENT  |  ORIGIN X LEAGUE",
                     "Where each league's arrivals come from, by region",
                     "Row % of each league's arrivals 2011-12 to 2025-26. Non-European and dual nationals grouped by non-European passport.",
                     SRC, (0.18, 0.1, 0.77, 0.66))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("f", [CANVAS, STEEL, INK])
    v = t.values.copy(); v[:, 0] = np.nan
    ax.imshow(v, cmap=cm, aspect="auto", vmax=25)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            x = t.values[i, j]
            ax.text(j, i, f"{x:.1f}", ha="center", va="center", fontsize=10.5, color="white" if (j > 0 and x > 14) else INK,
                    weight="bold" if j == 0 else "normal")
    ax.set_xticks(range(len(GRP)), [g.replace(" / ", " /\n").replace(" & ", " &\n") for g in GRP], fontsize=10)
    ax.set_yticks(range(len(t)), t.index, fontsize=11)
    ax.axhline(4.5, color=CORAL, lw=2)
    ax.xaxis.tick_top(); ax.grid(False); ax.tick_params(length=0)
    return fig


def destinations(country, title):
    d = B()
    s = d[d.noneu & (d.origin_country == country)]
    t = pd.crosstab(s.season, s.league).reindex(columns=TOP5 + NEXT7).fillna(0)
    t = t.loc[:, t.sum() > 0]
    fig, ax = figure(f"RECRUITMENT  |  {country.upper()}  |  DESTINATIONS", title,
                     f"Arrivals holding a {country} passport (only or dual), per season and destination league. n = {len(s):,}.",
                     SRC, (0.07, 0.12, 0.72, 0.68))
    cols = [LEAGC[l] for l in t.columns]
    alphas = [1 if l in TOP5 else .55 for l in t.columns]
    bot = np.zeros(len(t))
    for l, c, a in zip(t.columns, cols, alphas):
        ax.bar(t.index, t[l], bottom=bot, color=c, alpha=a, width=.8, label=l)
        bot += t[l].values
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=10)
    seasons_axis(ax, d); ax.set_ylabel("arrivals", fontsize=12)
    tidy(ax)
    return fig


@chart(48, "brazil_destinations")
def t48():
    return destinations("Brazil", "Where Brazilian players go")


@chart(49, "argentina_destinations")
def t49():
    return destinations("Argentina", "Where Argentine players go")


@chart(50, "japan_destinations")
def t50():
    return destinations("Japan", "Where Japanese players go")


@chart(51, "usa_destinations")
def t51():
    return destinations("United States", "Where American players go")


def selling_clubs(regions, title, eyebrow, n=25):
    d = B()
    s = d[d.out_eu_club & d.from_reg.isin(regions)]
    g = s.groupby(["from_club", "from_country"]).agg(n=("player", "size"), t5=("block", lambda x: (x == "Top 5").sum())).sort_values("n").tail(n)
    fig, ax = figure(eyebrow, title,
                     "Arrivals 2011-12 to 2025-26 signed from that club. Dark = to a Top 5 league, coral = to a next 7 league.",
                     SRC, (0.25, 0.1, 0.69, 0.72))
    y = np.arange(len(g))
    ax.barh(y, g.t5, color=INK, height=.72)
    ax.barh(y, g.n - g.t5, left=g.t5, color=CORAL, height=.72)
    for i, r in enumerate(g.itertuples()):
        ax.text(r.n + .2, i, str(r.n), va="center", fontsize=9.5, color=MUTED)
    ax.set_yticks(y, [f"{c} ({k})" for c, k in g.index], fontsize=9.5)
    ax.set_xlabel("arrivals", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(52, "african_selling_clubs")
def t52():
    return selling_clubs(["Sub-Saharan Africa"], "The African clubs and academies that sell to Europe",
                         "RECRUITMENT  |  SOURCE CLUBS  |  SUB-SAHARAN AFRICA")


@chart(53, "north_american_and_asian_selling_clubs")
def t53():
    return selling_clubs(["North & Central America", "Asia & Oceania"], "The North American and Asian clubs that sell the most",
                         "RECRUITMENT  |  SOURCE CLUBS  |  MLS, LIGA MX, J.LEAGUE, A-LEAGUE")


@chart(54, "passport_of_players_from_non_european_clubs")
def t54():
    d = B()
    s = d[d.out_eu_club]
    t = 100 * pd.crosstab(s.from_reg, s.ptype, normalize="index").reindex(index=REGS, columns=["Non-European", "Diaspora", "European"]).fillna(0)
    n = s.from_reg.value_counts()
    fig, ax = figure("RECRUITMENT  |  SOURCE CLUBS  |  WHO THEY SELL",
                     "Who is signed from clubs outside Europe",
                     "Arrivals signed from a club outside Europe, by the region of the selling club and the player's passport type.",
                     "Note: Europeans signed from the Gulf, MLS or Asia are often players returning to Europe. " + SRC, (0.22, 0.13, 0.72, 0.62))
    y = np.arange(len(t))[::-1]
    left = np.zeros(len(t))
    for c in t.columns:
        ax.barh(y, t[c], left=left, color=TYPEC[c], height=.68, label=c)
        for yi, l, v in zip(y, left, t[c]):
            if v >= 5:
                ax.text(l + v / 2, yi, f"{v:.0f}%", ha="center", va="center", color="white" if c != "European" else INK, fontsize=11, weight="bold")
        left += t[c].values
    ax.set_yticks(y, [f"{r}  ({n[r]})" for r in t.index], fontsize=11)
    ax.set_xlim(0, 100); ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.0), ncol=3, fontsize=11.5)
    tidy(ax, "x")
    return fig


# ---------------------------------------------------------------- pathway, extended

@chart(55, "direct_share_by_region_over_time")
def t55():
    d = B()
    d = d[d.ptype == "Non-European"]
    fig, ax = figure("RECRUITMENT  |  PATHWAY  |  BY REGION",
                     "Signed straight from home, region by region",
                     "Non-European-passport arrivals (no European passport): share signed directly from a club outside Europe, three-season rolling mean.",
                     SRC, (0.07, 0.12, 0.74, 0.68))
    ser = {r: share_by(d[d.origin_region == r], "out_eu_club").rolling(3, min_periods=1).mean() for r in REGS if r != "Caribbean"}
    lines(ax, ser, REGC, gap=4)
    seasons_axis(ax, d); ax.set_ylabel("% signed from outside Europe", fontsize=12); ax.set_ylim(0, 100); ax.set_xlim(2010.6, 2025.4)
    return fig


@chart(56, "stepping_stone_countries_for_top5")
def t56():
    d = B()
    s = d[(d.block == "Top 5") & d.ptype.eq("Non-European") & ~d.out_eu_club & d.from_country.notna()]
    vc = s.from_country.value_counts().head(20)[::-1]
    fig, ax = figure("RECRUITMENT  |  STEPPING STONES  |  COUNTRIES",
                     "Where the Top 5 finds non-European players inside Europe",
                     "Top 5 arrivals with a non-European passport only, signed from a European club: country of the selling club.",
                     SRC, (0.17, 0.1, 0.77, 0.72))
    y = np.arange(len(vc))
    ax.barh(y, vc.values, color=[INK if c in TOP5_COUNTRIES else CORAL if c in NEXT7_COUNTRIES else "#A9B4BA" for c in vc.index], height=.72)
    for i, v in enumerate(vc.values):
        ax.text(v + 3, i, f"{v}  ({100 * v / len(s):.0f}%)", va="center", fontsize=10, color=MUTED)
    ax.set_yticks(y, vc.index, fontsize=11); ax.set_xlabel("arrivals (dark = Top 5 country, coral = next 7 country)", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(57, "previous_club_country_by_origin_region_top5")
def t57():
    d = B()
    s = d[(d.block == "Top 5") & d.ptype.eq("Non-European")]
    s = s.assign(src=np.select([s.out_eu_club, s.from_country.isin(TOP5_COUNTRIES), s.from_country.isin(NEXT7_COUNTRIES)],
                               ["Outside Europe", "Top 5 country", "Next 7 country"], "Rest of Europe"))
    cats = ["Outside Europe", "Next 7 country", "Top 5 country", "Rest of Europe"]
    t = 100 * pd.crosstab(s.origin_region, s.src, normalize="index").reindex(index=REGS, columns=cats).fillna(0)
    n = s.origin_region.value_counts()
    fig, ax = figure("RECRUITMENT  |  PATHWAY  |  TOP 5",
                     "How each region's players reach the Top 5",
                     "Top 5 arrivals with a non-European passport only, by region of origin and the country of the selling club.",
                     SRC, (0.22, 0.13, 0.72, 0.62))
    y = np.arange(len(t))[::-1]
    left = np.zeros(len(t))
    for c, col in zip(cats, [CORAL, AMBER, INK, "#A9B4BA"]):
        ax.barh(y, t[c], left=left, color=col, height=.68, label=c)
        for yi, l, v in zip(y, left, t[c]):
            if v >= 5:
                ax.text(l + v / 2, yi, f"{v:.0f}%", ha="center", va="center", color="white" if col != "#A9B4BA" else INK, fontsize=11, weight="bold")
        left += t[c].values
    ax.set_yticks(y, [f"{r}  ({n.get(r, 0)})" for r in t.index], fontsize=11)
    ax.set_xlim(0, 100); ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.0), ncol=4, fontsize=11.5)
    tidy(ax, "x")
    return fig


@chart(58, "graduation_rate_next7_to_top5")
def t58():
    d = B()
    t5 = d[d.block == "Top 5"].groupby("player_id").season.min()
    s = d[(d.block == "Next 7") & (d.season <= 2021)].copy()
    s["grad"] = [int(pid in t5.index and t5[pid] > se) for pid, se in zip(s.player_id, s.season)]
    s = s.sort_values("season").drop_duplicates("player_id")
    g = s.groupby("grp").grad.agg(["mean", "count"]).reindex(GRP)
    from common import wilson
    p, lo, hi = wilson(g["mean"] * g["count"], g["count"])
    fig, ax = figure("RECRUITMENT  |  PATHWAY  |  NEXT 7 TO TOP 5",
                     "Who moves up from the next 7 leagues to the Top 5",
                     "Players whose first arrival in a next 7 league was in 2011-12 to 2021-22: share with a later arrival in a Top 5 league. Bars = 95% CI.",
                     "Note: at least four seasons of follow-up for every player. " + SRC, (0.24, 0.12, 0.7, 0.66))
    y = np.arange(len(g))[::-1]
    for yi, (r, row), a, b, c in zip(y, g.iterrows(), 100 * p, 100 * lo, 100 * hi):
        ax.plot([b, c], [yi, yi], color=GRPC[r], lw=2.5, alpha=.5)
        ax.scatter(a, yi, s=110, color=GRPC[r], zorder=3, edgecolor=CANVAS)
        ax.text(c + .4, yi, f"{a:.1f}%  (n={int(row['count']):,})", va="center", fontsize=10.5)
    ax.set_yticks(y, g.index, fontsize=11.5); ax.set_xlim(0, 26); ax.set_xlabel("% later signed by a Top 5 club", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(59, "years_to_top5_by_region")
def t59():
    d = B()
    first = d.sort_values("season").drop_duplicates("player_id")[["player_id", "season", "block", "grp"]]
    t5 = d[d.block == "Top 5"].groupby("player_id").season.min().rename("t5")
    f = first[first.block == "Next 7"].join(t5, on="player_id").dropna(subset=["t5"])
    f["yrs"] = f.t5 - f.season
    f = f[f.season <= 2021]
    fig, ax = figure("RECRUITMENT  |  PATHWAY  |  TIME TO THE TOP",
                     "How long the step from the next 7 to the Top 5 takes",
                     "Players first seen arriving in a next 7 league (2011-12 to 2021-22) who later arrived in the Top 5: seasons between the two moves.",
                     SRC, (0.24, 0.12, 0.7, 0.66))
    for i, r in enumerate(GRP[::-1]):
        x = f[f.grp == r].yrs
        if len(x) < 10:
            continue
        q1, m, q3 = np.percentile(x, [25, 50, 75])
        ax.add_patch(Rectangle((q1, i - .3), max(q3 - q1, .08), .6, color=GRPC[r], alpha=.8, lw=0))
        ax.plot([m, m], [i - .3, i + .3], color=INK, lw=3)
        ax.text(q3 + .15, i, f"median {m:.0f}, mean {x.mean():.1f}  (n={len(x)})", va="center", fontsize=10.5)
    ax.set_yticks(range(len(GRP)), GRP[::-1], fontsize=11.5); ax.set_xlabel("seasons", fontsize=12); ax.set_xlim(0, 8)
    tidy(ax, "x")
    return fig


@chart(60, "route_flows_into_top5")
def t60():
    from vx import sankey
    d = B()
    s = d[(d.block == "Top 5") & d.noneu]
    s = s.assign(src=np.select([s.out_eu_club, s.from_country.isin(TOP5_COUNTRIES), s.from_country.isin(NEXT7_COUNTRIES)],
                               ["Club outside Europe", "Club in a Top 5 country", "Club in a next 7 country"], "Club elsewhere in Europe"))
    fl = s.groupby(["origin_region", "src"]).size().reset_index(name="value").rename(columns={"origin_region": "src_", "src": "dst"})
    fl = fl.rename(columns={"src_": "src"})
    right = ["Club outside Europe", "Club in a next 7 country", "Club in a Top 5 country", "Club elsewhere in Europe"]
    fig, ax = figure("RECRUITMENT  |  FLOWS  |  INTO THE TOP 5",
                     "From origin to selling club: the road into the Top 5",
                     "Top 5 arrivals with a non-European passport (only or dual), 2011-12 to 2025-26. Left = region of origin, right = selling club.",
                     SRC, (0.12, 0.08, 0.76, 0.74))
    sankey(ax, fl, REGS, right, REGC, dict(zip(right, [CORAL, AMBER, INK, "#A9B4BA"])), fs=11)
    return fig


# ---------------------------------------------------------------- diaspora, extended

@chart(61, "diaspora_top_pairs_trend")
def t61():
    d = B()
    s = d[d.ptype == "Diaspora"].copy()
    s["eu"] = np.where(s.nat1_reg == "Europe", s.nat1, s.nat2)
    s["pair"] = s.origin_country + " + " + s.eu
    top = s.pair.value_counts().head(12).index
    fig, _ = figure("RECRUITMENT  |  DIASPORA  |  PASSPORT PAIRS OVER TIME",
                    "The 12 biggest passport pairs, season by season",
                    "Dual-national arrivals into the 12 leagues per season, by non-European + European passport.",
                    SRC, None)

    def draw(ax, p):
        t = s[s.pair == p].groupby("season").size().reindex(range(2011, 2026)).fillna(0)
        reg = s[s.pair == p].origin_region.iloc[0]
        ax.bar(t.index, t.values, color=REGC[reg], width=.8)
        ax.set_title(f"{p}  ({int(t.sum())})", fontsize=11)
        xticks3(ax); ax.tick_params(axis="y", labelsize=8)
    mult(fig, top, draw)
    return fig


@chart(62, "france_diaspora_heritage_trend")
def t62():
    d = B()
    s = d[(d.ptype == "Diaspora") & ((d.nat1 == "France") | (d.nat2 == "France"))]
    top = s.origin_country.value_counts().head(8).index
    t = pd.crosstab(s.season, s.origin_country).reindex(columns=top).fillna(0)
    fig, ax = figure("RECRUITMENT  |  DIASPORA  |  FRANCE",
                     "French dual nationals: the second passport, season by season",
                     "Arrivals into the 12 leagues holding a French passport and a non-European one, by the non-European passport.",
                     "Note: Guadeloupe and Martinique are French overseas departments listed separately by Transfermarkt. " + SRC,
                     (0.07, 0.12, 0.74, 0.68))
    cols = [CORAL, STEEL, AMBER, SAGE, PLUM, INK, "#6FA3B8", "#9C7A5B"]
    ax.stackplot(t.index, *[t[c] for c in top], colors=cols, lw=0, alpha=.92, labels=top)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=11)
    seasons_axis(ax, d); ax.set_xlim(2011, 2025); ax.set_ylabel("arrivals", fontsize=12)
    tidy(ax)
    return fig


@chart(63, "like_for_like_positions")
def t63():
    d = B()
    s = d[d.from_country.isin(TOP5_COUNTRIES + NEXT7_COUNTRIES)]
    s = s.assign(g=np.select([s.ptype.eq("European"), s.ptype.eq("Diaspora") & s.origin_region.eq("Sub-Saharan Africa"),
                              s.ptype.eq("Diaspora") & s.origin_region.eq("North Africa / Middle East"),
                              s.ptype.eq("Diaspora") & s.origin_region.eq("Caribbean"),
                              s.ptype.eq("Diaspora") & s.origin_region.eq("South America")],
                             ["European passport only", "Dual: Sub-Saharan Africa", "Dual: North Africa / Middle East",
                              "Dual: Caribbean", "Dual: South America"], "x"))
    s = s[s.g != "x"]
    order = ["European passport only", "Dual: South America", "Dual: Caribbean", "Dual: North Africa / Middle East", "Dual: Sub-Saharan Africa"]
    t = 100 * pd.crosstab(s.g, s.pos8, normalize="index").reindex(index=order, columns=POS8)
    n = s.g.value_counts()
    fig, ax = figure("RECRUITMENT  |  POSITIONS  |  LIKE FOR LIKE",
                     "Same European passport, same selling leagues, different positions",
                     "Arrivals signed from clubs in the 12 study countries only. European-passport players vs dual nationals by heritage region. Row %.",
                     "Note: this keeps the selling market constant; every player here holds a European passport. " + SRC, (0.22, 0.1, 0.74, 0.66))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("f", [CANVAS, "#9FC1D4", STEEL, INK])
    ax.imshow(t.values, cmap=cm, aspect="auto", vmin=0, vmax=25)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.values[i, j]
            ax.text(j, i, f"{v:.1f}%", ha="center", va="center", fontsize=12, color="white" if v > 15 else INK, weight="bold" if j in (0, 7) else "normal")
    ax.set_xticks(range(8), POS8, fontsize=12, weight="bold")
    ax.set_yticks(range(len(order)), [f"{g}  ({n[g]:,})" for g in order], fontsize=11)
    ax.xaxis.tick_top(); ax.grid(False); ax.tick_params(length=0)
    return fig


@chart(64, "dual_nationals_primary_passport")
def t64():
    d = B()
    s = d[d.ptype == "Diaspora"]
    s = s.assign(first_ne=s.nat1_reg.ne("Europe"))
    g = 100 * s.groupby("origin_country").first_ne.mean()
    n = s.origin_country.value_counts()
    g = g[n[g.index] >= 80].sort_values()
    regmap = s.drop_duplicates("origin_country").set_index("origin_country").origin_region
    fig, ax = figure("RECRUITMENT  |  DIASPORA  |  FIRST PASSPORT",
                     "Which passport Transfermarkt lists first for dual nationals",
                     "Dual nationals with 80+ arrivals: share where the non-European passport is listed first, often the national team the player chose.",
                     "Note: Transfermarkt's first nationality is a rough proxy, not an official record. " + SRC, (0.2, 0.1, 0.74, 0.72))
    y = np.arange(len(g))
    ax.barh(y, g.values, color=[REGC[regmap[c]] for c in g.index], height=.72)
    for i, (c, v) in enumerate(g.items()):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=10, color=MUTED)
    ax.set_yticks(y, [f"{c}  ({n[c]})" for c in g.index], fontsize=10)
    ax.set_xlim(0, 100); ax.set_xlabel("% with the non-European passport listed first", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(65, "diaspora_slope_by_league")
def t65():
    from fog import repel
    d = B().assign(dia=lambda x: x.ptype.eq("Diaspora"))
    e = share_by(d[d.season <= 2013], "dia", ("league",)).reindex(TOP5 + NEXT7)
    l = share_by(d[d.season >= 2023], "dia", ("league",)).reindex(TOP5 + NEXT7)
    fig, ax = figure("RECRUITMENT  |  DIASPORA  |  THEN AND NOW",
                     "Dual-national share: 2011-14 against 2023-26",
                     "Share of arrivals with a European and a non-European passport. Left = first three seasons, right = last three seasons.",
                     SRC, (0.25, 0.1, 0.5, 0.72))
    yl, yr = repel(e.values, 1.6), repel(l.values, 1.6)
    for (lg, a), b, ya, yb in zip(e.items(), l.values, yl, yr):
        c = INK if lg in TOP5 else CORAL
        ax.plot([0, 1], [a, b], color=c, lw=2.2, marker="o")
        ax.text(-.04, ya, f"{lg}  {a:.0f}%", ha="right", va="center", fontsize=10.5, color=c, weight="bold")
        ax.text(1.04, yb, f"{b:.0f}%  {lg}", ha="left", va="center", fontsize=10.5, color=c, weight="bold")
    ax.set_xticks([0, 1], ["2011-12 to 2013-14", "2023-24 to 2025-26"], fontsize=12, weight="bold")
    ax.set_yticks([]); ax.set_xlim(-.02, 1.02); ax.grid(False)
    return fig


# ---------------------------------------------------------------- money and age, extended

@chart(66, "total_fees_by_type_top5")
def t66():
    d = B()
    fig, _ = figure("RECRUITMENT  |  MONEY  |  TOTALS",
                    "Total published fees by passport type",
                    "Sum of published fees (EUR million) per season. Coral = non-European passport only, amber = dual, grey = European passport only.",
                    "Note: undisclosed fees are missing. " + SRC, None)
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax = fig.add_axes((0.06 + k * 0.47, 0.13, 0.41, 0.64))
        t = d[d.block == b].pivot_table(index="season", columns="ptype", values="fee_eur", aggfunc="sum")[["Non-European", "Diaspora", "European"]] / 1e6
        bot = np.zeros(len(t))
        for c in t.columns:
            ax.bar(t.index, t[c], bottom=bot, color=TYPEC[c], width=.8)
            bot += t[c].values
        ax.set_title(b, fontsize=15, color=BLOCKC[b]); ax.set_ylabel("EUR million", fontsize=11)
        ss = list(t.index)[::2]; ax.set_xticks(ss, [lbl(s) for s in ss], fontsize=9.5)
        tidy(ax)
    return fig


@chart(67, "fee_distribution_by_origin_top5")
def t67():
    d = B()
    s = d[(d.block == "Top 5") & d.paid]
    fig, ax = figure("RECRUITMENT  |  MONEY  |  DISTRIBUTION",
                     "What Top 5 clubs pay, by region of origin",
                     "Published fees for paid Top 5 arrivals 2011-12 to 2025-26 (log scale). Box = interquartile range, line = median, whiskers = 10th to 90th percentile.",
                     SRC, (0.24, 0.12, 0.7, 0.66))
    for i, r in enumerate(GRP[::-1]):
        x = s[s.grp == r].fee_eur / 1e6
        q10, q1, m, q3, q90 = np.percentile(x, [10, 25, 50, 75, 90])
        ax.plot([q10, q90], [i, i], color=GRPC[r], lw=1.4)
        ax.add_patch(Rectangle((q1, i - .3), q3 - q1, .6, color=GRPC[r], alpha=.85, lw=0))
        ax.plot([m, m], [i - .3, i + .3], color=INK, lw=3)
        ax.text(q90 * 1.1, i, f"€{m:.1f}M  (n={len(x):,})", va="center", fontsize=10.5)
    ax.set_xscale("log")
    ax.set_xlim(.1, 150); ax.set_xticks([.1, .3, 1, 3, 10, 30], ["0.1", "0.3", "1", "3", "10", "30"])
    ax.set_yticks(range(len(GRP)), GRP[::-1], fontsize=11.5); ax.set_xlabel("EUR million (log scale)", fontsize=12)
    tidy(ax, "x")
    return fig


@chart(68, "median_fee_by_origin_over_time")
def t68():
    d = B()
    s = d[(d.block == "Top 5") & d.paid].copy()
    s["per"] = pd.cut(s.season, [2010, 2013, 2016, 2019, 2022, 2025], labels=["11-14", "14-17", "17-20", "20-23", "23-26"])
    t = s.groupby(["per", "grp"], observed=True).fee_eur.median().unstack() / 1e6
    keep = ["European", "South America", "Sub-Saharan Africa", "North Africa / Middle East", "Asia & Oceania", "North & Central America"]
    fig, ax = figure("RECRUITMENT  |  MONEY  |  PRICE TREND",
                     "Median Top 5 fee by region of origin, in three-season blocks",
                     "Median published fee (EUR million) of paid Top 5 arrivals, per three-season block.",
                     "Note: nominal euros, no inflation adjustment. " + SRC, (0.07, 0.12, 0.74, 0.68))
    x = np.arange(len(t))
    from fog import repel
    ys = dict(zip(keep, repel([t[r].values[-1] for r in keep], .28)))
    for r in keep:
        ax.plot(x, t[r].values, color=GRPC[r], lw=2.6, marker="o", ms=6)
        ax.text(x[-1] + .08, ys[r], f"{r}  €{t[r].values[-1]:.1f}M", color=GRPC[r] if r != "European" else INK, fontsize=10.5, weight="bold", va="center")
    ax.set_xticks(x, t.index, fontsize=12); ax.set_ylabel("EUR million", fontsize=12); ax.set_xlim(-.2, len(x) - .5)
    tidy(ax)
    return fig


@chart(69, "free_transfer_share_by_type")
def t69():
    d = B()
    d = d.assign(free=d.fee_txt.str.contains("free", case=False))
    g = 100 * d.groupby(["grp", "block"]).free.mean().unstack().reindex(GRP)
    fig, ax = figure("RECRUITMENT  |  MONEY  |  FREE TRANSFERS",
                     "How often players arrive on a free transfer, by region of origin",
                     "Share of arrivals listed as a free transfer, 2011-12 to 2025-26.",
                     SRC, (0.1, 0.16, 0.84, 0.6))
    x = np.arange(len(g))
    for k, b in enumerate(["Top 5", "Next 7"]):
        ax.bar(x + (k - .5) * .38, g[b], width=.36, color=BLOCKC[b], label=b)
        for xi, v in zip(x, g[b]):
            ax.text(xi + (k - .5) * .38, v + .4, f"{v:.0f}%", ha="center", fontsize=10, color=BLOCKC[b], weight="bold")
    ax.set_xticks(x, [r.replace(" / ", " /\n").replace(" & ", " &\n") for r in g.index], fontsize=10.5)
    ax.set_ylabel("% free transfers", fontsize=12); ax.legend(fontsize=12)
    tidy(ax)
    return fig


@chart(70, "age_by_origin_region")
def t70():
    d = B().dropna(subset=["age"])
    fig, ax = figure("RECRUITMENT  |  AGE  |  BY ORIGIN",
                     "Age at arrival by region of origin",
                     "Age at arrival 2011-12 to 2025-26, all 12 leagues. Box = interquartile range, line = median, whiskers = 10th to 90th percentile.",
                     SRC, (0.24, 0.12, 0.7, 0.66))
    for i, r in enumerate(GRP[::-1]):
        x = d[d.grp == r].age
        q10, q1, m, q3, q90 = np.percentile(x, [10, 25, 50, 75, 90])
        ax.plot([q10, q90], [i, i], color=GRPC[r], lw=1.4)
        ax.add_patch(Rectangle((q1, i - .3), q3 - q1, .6, color=GRPC[r], alpha=.85, lw=0))
        ax.plot([m, m], [i - .3, i + .3], color=INK, lw=3)
        ax.text(q90 + .3, i, f"median {m:.0f}, U21 {100 * (x < 21).mean():.0f}%", va="center", fontsize=10.5)
    ax.set_yticks(range(len(GRP)), GRP[::-1], fontsize=11.5); ax.set_xlabel("Age", fontsize=12); ax.set_xlim(17, 38)
    tidy(ax, "x")
    return fig


# ---------------------------------------------------------------- positions, extended

def pos_trend(pos_set, title, eyebrow, ylab):
    d = B()
    d = d.assign(x=d.pos8.isin(pos_set))
    fig, ax = figure(eyebrow, title,
                     f"Share of arrivals per region of origin, three-season rolling mean. All 12 leagues.",
                     SRC, (0.07, 0.12, 0.74, 0.68))
    keep = ["European", "South America", "Sub-Saharan Africa", "North Africa / Middle East", "Caribbean", "Asia & Oceania"]
    ser = {r: share_by(d[d.grp == r], "x").rolling(3, min_periods=1).mean() for r in keep}
    lines(ax, ser, GRPC, fmt="{:.1f}%", gap=1.2 if "GK" in pos_set else 2.5)
    seasons_axis(ax, d); ax.set_ylabel(ylab, fontsize=12); ax.set_xlim(2010.6, 2025.4); ax.set_ylim(bottom=0)
    return fig


@chart(71, "gk_share_over_time_by_region")
def t71():
    return pos_trend({"GK"}, "Goalkeeper share over time: is the gap closing?", "RECRUITMENT  |  POSITIONS  |  GOALKEEPERS", "% goalkeepers")


@chart(72, "attack_share_over_time_by_region")
def t72():
    return pos_trend({"Winger", "Striker"}, "Wingers and strikers over time, by region of origin", "RECRUITMENT  |  POSITIONS  |  FRONT LINE", "% wingers + strikers")


@chart(73, "position_residuals_by_region")
def t73():
    d = B().dropna(subset=["pos8"])
    obs = pd.crosstab(d.grp, d.pos8).reindex(index=GRP, columns=POS8)
    ex = np.outer(obs.sum(1), obs.sum(0)) / obs.values.sum()
    res = (obs - ex) / np.sqrt(ex)
    share = 100 * obs.div(obs.sum(1), axis=0)
    fig, ax = figure("RECRUITMENT  |  POSITIONS  |  EIGHT ROLES",
                     "Which roles each region is signed for, more or less than expected",
                     "Cell = row % of arrivals in that role. Colour = Pearson residual against the pooled position mix: coral = more, steel = fewer.",
                     "Note: |residual| above 2 is a clear gap. " + SRC, (0.22, 0.1, 0.74, 0.66))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("d", [STEEL, CANVAS, CORAL])
    ax.imshow(res.values, cmap=cm, aspect="auto", vmin=-12, vmax=12)
    for i in range(res.shape[0]):
        for j in range(res.shape[1]):
            ax.text(j, i, f"{share.values[i, j]:.1f}%\n({res.values[i, j]:+.1f})", ha="center", va="center", fontsize=10,
                    weight="bold" if abs(res.values[i, j]) >= 2 else "normal")
    ax.set_xticks(range(8), POS8, fontsize=12, weight="bold")
    ax.set_yticks(range(len(GRP)), [f"{g}  ({obs.sum(1)[g]:,})" for g in GRP], fontsize=11)
    ax.xaxis.tick_top(); ax.grid(False); ax.tick_params(length=0)
    return fig


@chart(74, "position_by_nationality_heatmap")
def t74():
    d = B().dropna(subset=["pos8"])
    d = d.assign(g2=np.where(d.ptype == "European", "European passport only", d.origin_country))
    vc = d.g2.value_counts()
    cs = [c for c in vc.index if vc[c] >= 150][:26]
    t = 100 * pd.crosstab(d[d.g2.isin(cs)].g2, d[d.g2.isin(cs)].pos8, normalize="index").reindex(columns=POS8)
    t = t.sort_values("GK", ascending=False)
    fig, ax = figure("RECRUITMENT  |  POSITIONS  |  BY NATIONALITY",
                     "The role mix of every nationality with 150+ arrivals",
                     "Row % of arrivals 2011-12 to 2025-26 by role, sorted by goalkeeper share. Non-European and dual nationals by non-European passport.",
                     SRC, (0.2, 0.11, 0.76, 0.65))
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("f", [CANVAS, "#9FC1D4", STEEL, INK])
    ax.imshow(t.values, cmap=cm, aspect="auto", vmin=0, vmax=35)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.values[i, j]
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=9, color="white" if v > 22 else INK)
    ax.set_xticks(range(8), POS8, fontsize=11.5, weight="bold")
    ax.set_yticks(range(len(t)), [f"{c}  ({vc[c]:,})" for c in t.index], fontsize=9.5)
    ax.xaxis.tick_top(); ax.grid(False); ax.tick_params(length=0)
    return fig


@chart(75, "fee_by_position_and_origin")
def t75():
    d = B().dropna(subset=["pos8"])
    s = d[(d.block == "Top 5") & d.paid]
    keep = ["European", "South America", "Sub-Saharan Africa", "North Africa / Middle East"]
    t = s[s.grp.isin(keep)].groupby(["pos8", "grp"]).fee_eur.median().unstack().reindex(index=POS8, columns=keep) / 1e6
    n = s[s.grp.isin(keep)].groupby(["pos8", "grp"]).size().unstack().reindex(index=POS8, columns=keep)
    fig, ax = figure("RECRUITMENT  |  MONEY  |  BY ROLE",
                     "What Top 5 clubs pay per role, by region of origin",
                     "Median published fee (EUR million) for paid Top 5 arrivals 2011-12 to 2025-26. Cells with fewer than 15 deals are greyed out.",
                     SRC, (0.1, 0.13, 0.84, 0.64))
    x = np.arange(len(POS8))
    w = .2
    for k, r in enumerate(keep):
        vals = t[r].values
        ok = n[r].fillna(0).values >= 15
        ax.bar(x + (k - 1.5) * w, np.where(ok, vals, 0), width=w * .95, color=GRPC[r] if r != "European" else INK, label=r)
        ax.bar(x + (k - 1.5) * w, np.where(~ok, np.nan_to_num(vals), 0), width=w * .95, color=HAIR)
        for xi, v, o in zip(x, vals, ok):
            if o and not np.isnan(v):
                ax.text(xi + (k - 1.5) * w, v + .08, f"{v:.1f}", ha="center", fontsize=8.5, color=MUTED)
    ax.set_xticks(x, POS8, fontsize=12, weight="bold"); ax.set_ylabel("EUR million", fontsize=12); ax.set_ylim(0, 5.8)
    ax.legend(fontsize=11, ncol=4, loc="lower center", bbox_to_anchor=(.5, 1.0))
    tidy(ax)
    return fig


if __name__ == "__main__":
    only = {int(a) for a in sys.argv[1:]}
    todo = [(n, r) for n, r in sorted(C.REG) if n >= 33 and (not only or n in only)]
    print(sum(r() for _, r in todo), "of", len(todo), "saved")
