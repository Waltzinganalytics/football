# MLS Readiness for the Top 5 European Leagues

*Waltzing Analytics · Marc Lamberts · December 2026*

Thomas Müller said MLS players need more awareness, and that they lack the intensity and defensive commitment to make the step up to Europe. Can we measure that with data? And if so, what does an MLS player need to reach Top 5 level?

This study answers it in two layers:

1. **Team level (Opta events):** how MLS teams defend compared with the Premier League, LaLiga, Serie A, Bundesliga and Ligue 1.
2. **Player level (SkillCorner tracking + IMPECT events):** off-ball running, pressing, duels and reactions by position, with a concrete Top 5 bar for each metric.

## Short answer

- **Intensity: partly true.** MLS teams press as often as Top 5 teams, and MLS midfielders and wingers press *more* per 90. But MLS attackers and midfielders run less hard without the ball: high-intensity distance out of possession is 9% lower for wide attackers, 11% lower for centre-forwards and 5% lower for midfielders.
- **Defensive commitment: true for wide players.** MLS wide attackers cover 22% less high-intensity distance in defensive transition (recovery runs) and win fewer of their defensive duels. MLS centre-backs contest about 22% fewer aerial duels.
- **Awareness: mixed.** MLS players win clearly fewer second balls (15 to 19% fewer at every position except centre-forward), partly because Top 5 leagues are more direct. But MLS players intercept more and counter-press at least as often.
- **Centre-backs are the exception.** MLS centre-backs run more than Top 5 centre-backs, probably because MLS defences get stretched more often.

The gap Müller describes is real, but it is concentrated: **wide attackers, centre-forwards and midfielders running without the ball**, plus **second balls and aerial duels**. It is not a league-wide lack of pressing.

## Data

| Layer | Provider | MLS | Top 5 | Unit |
|---|---|---|---|---|
| Team | Opta events | 2022 to 2026 | 2022/23 to 2026/27 | 60 sampled matches per league-season |
| Player, running | SkillCorner physical | 2025 + 2026 | 2025/26 + 2026/27 | Per 30 min out of possession, or per 5 min of a defending phase |
| Player, events | IMPECT | 2026 | 2026/27 to date | Per 90 |

- Players need 600+ minutes at a position.
- Positions are Central Defender, Full Back, Midfield, Wide Attacker and Center Forward.
- Running is normalised by out-of-possession time, so differences in possession share and ball-in-play time across leagues do not bias it.
- Gaps are in Top 5 standard deviations (+ = MLS better). p-values come from bootstrapping matches (team level) or players (player level).
- The **Top 5 bar** is the level of a bottom-quartile Top 5 player (or club) on that metric: the minimum to be a credible Top 5 regular.

## 1. Team level

![MLS vs Top 5 gap](charts/Fog/01_mls_vs_t5_gap_fog.png)

On team event data, MLS sits inside the Top 5 range on most metrics.

- **Gaps:** aerial duels per match -17%, tackles + interceptions per 100 opponent passes -4% (below all five leagues), and fouls per defensive action +5%.
- **Where MLS is better:** interception share and high regains.
- **PPDA:** at the soft end of the range in 2026, but the season-to-season noise is large.

![Benchmark table](charts/Fog/04_benchmark_table_fog.png)

![PPDA trend](charts/Fog/02_ppda_trend_fog.png)

21 of 28 MLS clubs clear the Top 5 bottom-quartile bar on a combined index of the nine metrics.

![Club readiness](charts/Fog/03_mls_club_readiness_fog.png)

Event data only sees actions on the ball. Müller is mostly talking about work off the ball, which is why the second layer uses tracking data.

## 2. Player level, by position

![Player gap matrix](charts/Fog/05_player_gap_matrix_fog.png)

### Intensity

| Position | HI distance out of possession, MLS vs Top 5 | Sprints out of possession | Presses per 90 |
|---|---|---|---|
| Central Defender | **+6%** | +4% | -4% |
| Full Back | -1% | -5% | 0% |
| Midfield | **-5%** | **-15%** | **+10%** |
| Wide Attacker | **-9%** | **-13%** | **+9%** |
| Center Forward | **-11%** | **-13%** | -6% |

Bold = significant at 5%.

![Off-ball HI by position](charts/Fog/06_offball_hi_by_position_fog.png)

### Commitment

- **Wide attackers in defensive transition:** 200 m vs 254 m high-intensity distance per 5 minutes of the phase (-22%). They also win fewer defensive ground duels and fewer balls in transition.
- **Full-backs in transition:** -4% high-intensity distance.
- **Defensive aerial duels:** fewer for centre-backs (1.84 vs 2.35 per 90), midfielders and centre-forwards.

### Awareness

- **Second balls won:** 15 to 19% lower for centre-backs, full-backs, midfielders and wide attackers. This is the clearest awareness signal, but part of it is league directness: the Premier League and Bundesliga produce more second-ball situations.
- **Interceptions as a share of ball wins:** about 10% higher in MLS at every position.
- **Counter-presses after an own ball loss:** level or higher in MLS.

## 3. What an MLS player needs

![Position benchmarks](charts/Fog/07_position_benchmarks_fog.png)

The bars for the biggest gaps:

| Position | Metric | Top 5 bar | MLS median | MLS players clearing it |
|---|---|---|---|---|
| Wide Attacker | HI distance out of possession (m per 30 min) | ≥ 385 | 423 | 62% |
| Wide Attacker | HI distance in defensive transition (m per 5 min) | ≥ 177 | 200 | 60% |
| Wide Attacker | Second balls won per 90 | ≥ 1.7 | 1.7 | 49% |
| Center Forward | HI distance out of possession | ≥ 328 | 355 | 62% |
| Center Forward | Sprints out of possession (per 30 min) | ≥ 3.7 | 4.2 | 61% |
| Midfield | HI distance out of possession | ≥ 432 | 480 | 69% |
| Midfield | Sprints out of possession | ≥ 3.3 | 3.8 | 61% |
| Central Defender | Defensive aerial duels per 90 | ≥ 1.8 | 1.8 | 53% |
| Full Back | Second balls won per 90 | ≥ 1.9 | 1.9 | 52% |

The median MLS player clears most bars. The problem is the tail: roughly a third to a half of MLS players at these positions sit below the Top 5 floor on at least one of these metrics.

## 4. MLS 2026 players already at Top 5 level

![Top 5 ready](charts/Fog/08_mls_2026_t5_ready_fog.png)

The readiness score is each player's average percentile against Top 5 players in the same position across all 16 metrics (50 = median Top 5 player). Top 3 per position:

- **Midfield:** Andrés Cubas (79), Chris Durkin (75), Cristian Roldán (71)
- **Central Defender:** Justin Che (76), Olwethu Makhanya (74), Dylan Nealis (74)
- **Full Back:** Matthew Dos Santos (72), Leonardo Barroso (70), Jamar Ricketts (69)
- **Wide Attacker:** Peglow (71), Indiana Vassilev (67), Elias Saad (61)
- **Center Forward:** Ezekiel Alladoh (70), Julian Hall (69), Hugo Cuypers (68)

## Limitations

- **Team level:** the Opta cache has 60 sampled matches per league-season, so single seasons are noisy.
- **IMPECT Top 5:** 2026/27 covers about 15 matches per team so far.
- **Player linking:** SkillCorner and IMPECT players are linked by birth date and surname (286 MLS 2026 players with 900+ minutes in both).
- **Second balls and aerial duels** depend partly on how direct a league is, not only on the individual.
- **Scanning** (head movement before receiving), the purest awareness measure, is not in either dataset.

## Repository

| Path | What |
|---|---|
| `metrics.py`, `analyse.py`, `charts.py` | Team-level metrics, benchmarks and charts 01 to 04 |
| `player_level/pull_impect_t5.py` | Refreshes IMPECT player KPIs (MLS 2026 + Top 5 2026/27) |
| `player_level/pull_skillcorner.py` | SkillCorner physical, split by possession and defending phase |
| `player_level/analyse_players.py` | 16 metrics x 5 positions, gaps, bars, readiness |
| `player_level/charts_players.py` | Charts 05 to 08 |
| `*.csv` | Aggregated outputs |
| `charts/`, `player_level/charts/` | Every chart in seven WA themes (Cream, Clay, Espresso, Fog, Dusk, Navy, xHotspur) |

Raw provider data (Opta, IMPECT, SkillCorner) is licensed and not included. Charts use the WA house style library (`wa_style_*`, `wa_all`).

Data: Opta, SkillCorner, IMPECT. Analysis and charts: Marc Lamberts, Waltzing Analytics.
