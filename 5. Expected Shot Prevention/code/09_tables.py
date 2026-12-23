"""Tables for the article: keeper actions in Opta and in IMPECT, existing models -> Visuals/<Theme>/

  python 09_tables.py            Navy only
  python 09_tables.py --all      all seven themes
"""
import importlib
import sys
import pandas as pd

b = importlib.import_module("06_charts")
SRC = {"cross": "Crosses", "set_piece_delivery": "Corners and free kicks", "direct_ball_in_behind": "Deep forward balls",
       "other": "Other final-third passes", "dribble_or_carry": "Take-ons", "rebound_or_loose_ball": "Loose touches",
       "deep_forward_ball": "Deep forward balls", "carry": "Carries", "throw_in": "Throw-ins", "cutback": "Cutbacks"}
OPTA = {"controlled_collection": ("Pick-up or recovery", "Gathers a played or loose ball"), "claim": ("Claim", "Catches a high ball"),
        "punch": ("Punch", "Fists a high ball away"), "sweep": ("Sweep", "Leaves the line to reach it first"),
        "clearance": ("Clearance", "Kicks the ball away"), "smother": ("Smother or tackle", "Goes down at an attacker's feet"),
        "other_intervention": ("Other", "Interceptions, blocks, touches")}
IMPECT = {"catch_high": ("High catch", "Catches a ball in the air"), "catch_low": ("Low catch", "Catches a ball along the ground"),
          "punch_or_parry": ("Punch or parry", "Gets a hand to it, does not hold it"), "regain": ("Regain", "Wins a loose ball"),
          "regain_and_clear": ("Regain, then cleared", "Wins it and plays it away"),
          "other_intervention": ("Other", "Interceptions, duels, clearances")}


def table(folder, rows, credit, eyebrow, title, notes):
    d = pd.read_parquet(folder / "opportunities.parquet", columns=["match_id", "took", "response", "origin"])
    d["origin"] = d.origin.replace({"corner": "set_piece_delivery", "free_kick": "set_piece_delivery"})     # as in Opta
    m, k = d.match_id.nunique(), d[d.took == 1]
    assert set(k.response) == set(rows)
    n = k.response.value_counts()

    def build(s):
        W, rh = 11.0, .58
        H = 3.4 + .2 * len(notes) + rh * len(n)
        fig, ax, fx, fy = s.setup_figure(W, H)
        s.draw_masthead(fig, ax, fx, fy, eyebrow, title, f"{len(k):,} actions in {m:,} matches, saves and passing excluded")
        s.draw_footer(fig, ax, fx, fy, "")
        b.draw_provider_credit(ax, fx, fy, s, [credit])
        T = lambda x, y, t, size=10, c=s.INK, ha="left": ax.text(fx(x), fy(y), t, transform=ax.transAxes, ha=ha, va="center", fontsize=size, color=c, family=s.SANS)
        line = lambda y, w: ax.plot([fx(.6), fx(W - .6)], [fy(y)] * 2, transform=ax.transAxes, color=s.HAIR, lw=w)
        for i, t in enumerate(notes[::-1]):
            T(.6, .76 + .2 * i, t, 8.4, s.MUTED)
        top = H - 2.15
        for x, t, ha in ((.6, "Action", "left"), (5.85, "Share", "right"), (6.95, "Per match", "right"), (7.45, "Most often from", "left")):
            T(x, top + .2, t, 8.6, s.MUTED, ha)
        line(top, 1.4)
        for i, (r, c) in enumerate(n.items()):
            y = top - rh * (i + .5)
            o = k.origin[k.response == r].value_counts(normalize=True)
            b.bold(T(.6, y, rows[r][0], 10.8), .4)
            T(2.5, y, rows[r][1], 9, s.MUTED)
            T(5.85, y, f"{c / len(k):.0%}", 13, s.CORAL if i == 0 else s.INK, "right")
            T(6.95, y, f"{c / m:.1f}", 11, s.INK, "right")
            T(7.45, y, f"{SRC[o.index[0]]} ({o.iloc[0]:.0%})", 9.6)
            line(y - rh / 2, .8)
        return fig
    return build


TABLES = {"25_table_actions_opta": table(b.D, OPTA, "opta", b.SPAN, "What a goalkeeper does, in Opta",
                                         ["Answers to an opponent ball within 8 seconds. Per match: both goalkeepers together."]),
          "26_table_actions_impect": table(b.ROOT / "IMPECT/data", IMPECT, "impect", "Eredivisie 2024/25 and 2025/26", "What a goalkeeper does, in IMPECT",
                                           ["Answers to an opponent ball within 8 seconds. Per match: both goalkeepers together.",
                                            "Punch or parry: recorded as a save, but without a shot before it."])}
MODELS = [("PSxG, goals prevented", "", "Saves, against the difficulty of the shot", "Everything before the shot"),
          ("xClaim", "StatsBomb, 2019", "How often a keeper comes for a ball", "What coming for it is worth"),
          ("Goalkeeper framework", "Yam, 2019", "Saves, claims, defensive actions, passing", "What a claim is worth"),
          ("Goals added", "American Soccer Analysis, 2021", "Change in possession value after an action", "Danger that would have come later"),
          ("xClaim with value", "Doyle, 2026", "Claims and their value, against expected", "Everything except crosses"),
          ("VAEP", "Decroos et al., 2019", "Value of every action on the ball", "Balls the keeper leaves alone"),
          ("OBV", "StatsBomb", "Value of every action on the ball", "Balls the keeper leaves alone"),
          ("GPS", "Zhou, 2025", "Positioning, from tracking data", "Leagues without tracking data"),
          ("Expected Shot Prevention", "This model", "Shots prevented, saves and passing excluded", "Positioning, and the quality of the chance")]


def models(s):
    W, rh = 11.0, .62
    H = 3.0 + rh * len(MODELS)
    fig, ax, fx, fy = s.setup_figure(W, H)
    s.draw_masthead(fig, ax, fx, fy, "Goalkeeper models", "What exists already", "What each model measures, and what it leaves open")
    s.draw_footer(fig, ax, fx, fy, "Based on the published articles and papers")
    T = lambda x, y, t, size, c: ax.text(fx(x), fy(y), t, transform=ax.transAxes, va="center", fontsize=size, color=c, family=s.SANS)
    line = lambda y, w: ax.plot([fx(.6), fx(W - .6)], [fy(y)] * 2, transform=ax.transAxes, color=s.HAIR, lw=w)
    top = H - 2.15
    for x, t in ((.6, "Model"), (3.5, "Measures"), (7.2, "Leaves open")):
        T(x, top + .2, t, 8.6, s.MUTED)
    line(top, 1.4)
    for i, (name, who, what, gap) in enumerate(MODELS):
        y, own = top - rh * (i + .5), i == len(MODELS) - 1
        b.bold(T(.6, y + (.11 if who else 0), name, 10.8, s.CORAL if own else s.INK), .4)
        if who:
            T(.6, y - .13, who, 8.2, s.MUTED)
        T(3.5, y, what, 9.8, s.INK)
        T(7.2, y, gap, 9.8, s.INK)
        line(y - rh / 2, .8)
    return fig


TABLES["27_table_existing_models"] = models
def crosses(s):
    d = pd.read_parquet(b.D / "opportunities.parquet", columns=["row", "origin", "took", "shot_10"])
    d = d[d.origin == "cross"].merge(pd.read_parquet(b.D / "nuisance.parquet")[["row", "mu0"]], on="row")
    left, taken = d[d.took == 0], d[d.took == 1]
    e = b.eff
    fair = e[(e["sample"] == "all") & (e.by == "origin") & (e.group == "cross")].est.item()
    p0, p1, p2 = left.shot_10.mean(), taken.mu0.mean(), taken.shot_10.mean()
    print(f"left {p0:.4f}  taken if left {p1:.4f}  after {p2:.4f}  naive {p0 - p2:.4f}  fair {fair:.4f}")
    W, H, rh = 11.0, 6.95, .62
    fig, ax, fx, fy = s.setup_figure(W, H)
    s.draw_masthead(fig, ax, fx, fy, b.SPAN, "Why similar balls matter", "Chance of an opponent shot within 10 seconds of an open-play cross")
    s.draw_footer(fig, ax, fx, fy, "")
    b.draw_provider_credit(ax, fx, fy, s, ["opta"])
    T = lambda x, y, t, size, c=s.INK, ha="left": ax.text(fx(x), fy(y), t, transform=ax.transAxes, ha=ha, va="center", fontsize=size, color=c, family=s.SANS)
    line = lambda y, w: ax.plot([fx(.6), fx(W - .6)], [fy(y)] * 2, transform=ax.transAxes, color=s.HAIR, lw=w)
    T(1.9, .30, b.CREDIT, 7.4, s.MUTED)
    T(.6, .72, "Similar crosses: the model's estimate for the crosses that keepers took, had they been left alone.", 8.4, s.MUTED)

    def block(top, head, val, rows):
        T(.6, top + .2, head, 8.6, s.MUTED); T(W - .6, top + .2, val, 8.6, s.MUTED, "right")
        line(top, 1.4)
        for i, (name, sub, v, c) in enumerate(rows):
            y = top - rh * (i + .5)
            b.bold(T(.6, y, name, 10.8), .4)
            T(5.0, y, sub, 9, s.MUTED)
            T(W - .6, y, v, 14, c, "right")
            line(y - rh / 2, .8)
    top = H - 2.15
    block(top, "Crosses", "Chance of a shot",
          [("Left alone", f"All {len(left):,} of them", f"{p0:.0%}", s.INK),
           ("Taken, if left alone", "What the model expects", f"{p1:.0%}", s.INK),
           ("Taken, after the action", f"What happened, {len(taken):,} crosses", f"{p2:.0%}", s.INK)])
    block(top - 3 * rh - .55, "Shots prevented per 100 crosses taken", "Shots",
          [("Against all crosses left alone", "", f"{(p0 - p2) * 100:.0f}", s.INK), ("Against similar crosses left alone", "", f"{fair * 100:.0f}", s.CORAL)])
    return fig


TABLES["28_table_crosses"] = crosses
if __name__ == "__main__":
    pick = [a for a in sys.argv[1:] if not a.startswith("--")] or list(TABLES)
    for name in pick:
        f = TABLES[name]
        b.render_all(f, name, b.OUT, themes=None if "--all" in sys.argv else ["Navy"])
