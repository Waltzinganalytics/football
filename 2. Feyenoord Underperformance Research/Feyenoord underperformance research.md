# Data analysis: Are Giovanni van Bronckhorst’s Feyenoord meeting their baseline or are they underperforming?

![two halves](visuals/01_two_halves.png)

What is happening at Feyenoord? The Dutch giants seemed to do well in the title race for the first few games of the season, but are now winless in 6 Eredivisie matches, which has seen them drop to 6th in the table. The differences are small at the top, but fans and pundits alike are worrying about the predictability and lack of scoring under Giovanni van Bronckhorst’s outfit.

When watching games you might feel that Feyenoord have been underperforming in terms of their abilities, but is this truly so? Are they underperforming or have they been overperforming in the first few games of the season?

In this article, I want to use data of the current season to answer a few questions:

1. Are Feyenoord underperforming or is this their baseline?
2. Has the opposition become stronger?
3. Have Feyenoord become too reliant on a select few?
4. Have Feyenoord become predictable?

Read also: [Ajax data analysis: Ideology and Pragmatism in 2021–2026](https://medium.com/@marclamberts/ajax-data-analysis-ideology-and-pragmatism-in-2021-2026-c0c3de8aaa8b)

## Contents

1. Data
2. Methodology
3. Where Feyenoord stand in the league
4. Results against chances
5. The quality of the chances
6. The strength of the opposition
7. How opponents played Feyenoord
8. Who played and who produced
9. The missing players
10. Player profiles
11. Routes into the final third
12. Getting into the box
13. How the chances were made
14. Conclusion

## Data representation and usage

There are many different data providers I can use here: StatsBomb, Opta, Wyscout, IMPECT, Skillcorner and more. Each provider comes with their own metrics, calculations, and limitations, and that’s important to know. I’m using IMPECT here because of their packing metrics and pressures.

The data was collected on 8 December 2026 and covers 134 matches, up to and including the matches of 6 December. Every team has played fifteen matches, except Excelsior and ADO Den Haag, who have played fourteen. In total that is around 390,000 on-ball actions and 3,804 shots. Feyenoord’s fifteen matches account for 272 of those shots.

I used four parts of the data:

- **Shots**, with location, body part, the pass before it and the goalkeeper’s position. These go into the xG and post-shot models.
- **Passes and carries**, with start and end location, pressure and phase of play. These are the basis for entries, crosses, through balls, shot assists and xDanger added.
- **Ball recoveries**, for how high each team wins the ball back.
- **Minutes played** per player per match, for the per-90 numbers and the selection chart.

To compare Feyenoord with the rest of the league, I use every team’s numbers from the same 134 matches. For the opponent questions I go one step further and use each opponent’s matches against everyone except Feyenoord, so Feyenoord’s own games don’t colour how strong an opponent looks.

The data has its limits. Event data only sees the ball, so off-ball runs, defensive shape and pressing without a ball action don’t show up directly. And all coordinates are turned so every team attacks from left to right, which is why “left” and “right” in this article are always from Feyenoord’s point of view.

## Methodology

From the JSON files, I have put in my definitions and calculations to flatten all data so it can be used across the different seasons. This makes it possible for me to use my own metrics, my own xG models, and others. I speak about my xDanger model, which will be explained later this week in a separate article.

There are different programming languages I use for analysis, but for the creation, cleaning, manipulating, and visualising data, I’m using Python. I guess, at some point I will talk about writing code in sport, but for now, you have to do with this. Other viable options to look at are R, Julia, Scala, and Java.

The model that’s central for my expected performances is my own xDanger model, version 3.1. It’s what I use to build my own expected goals (xG) as well as my expected danger (xDanger), which is built in Python and works on Opta and IMPECT data. There are two layers: shot models and possession models.

In this article, there are a few things I will use:

- Expected goals (xG)
- Post-shot xG (PSxG)
- xDanger and xDanger added
- Attacks
- Expected points (xPts)

Furthermore, I will look at two different sets of data. The split is made between the first 9 matches (up to 17 October) and the last 6 matches (up to 5 December). This is chosen because that is where results and performances break. Everything is per match, so a 9-match block and 6-match block can be compared.

There will be an opponent adjustment, which will be Feyenoord’s number minus the norm of the opposition. One small warning, it all contains small samples, so a little change can have a great effect.

## Where Feyenoord stand in the league

Feyenoord stand 6th in the league with 7 wins, 5 draws and 3 losses with 26 points. They scored 39 goals and conceded 22. They are 9 points behind PSV, 6 behind Ajax, 4 behind FC Twente and Heerenveen and 1 behind AZ. They have scored the third-most goals in the league, after PSV and Ajax. But the table only tells you what happened, not necessarily what should have happened.

![league points vs xpts](visuals/02_league_points_vs_xpts.png)

In the image above, you can see the standings based on expected points in the Eredivisie 2026–2027. As you can see Feyenoord are second with xPts, but 6th on actual points. Feyenoord have 31.6 xPts and 26 points, meaning that they are underperforming with -5.6 points.

Twente, Feyenoord and AZ are underperforming whilst PSV, Ajax, Heerenveen are overperforming. Three of the five teams above Feyenoord are there partly thanks to overperforming their chances.

xPts only looks at shots. So let’s look at the danger Feyenoord create before the shot.

![league xdanger](visuals/03_league_xdanger.png)

In the scatterplot above, you can see xDanger created per match vs xDanger allowed per match. The top right quadrant is the best, with fewest xDanger conceded and most xDanger created.

Feyenoord are second in the league with xDanger difference of +18.7. They score above AZ (+17.7), PSV (+16.7) and Ajax (+12.4). Their shot volume is 3rd in the league, with 272 shots, behind Twente (295) and Ajax (277) and ahead of PSV (267).

Looking at this over the full season so far, Feyenoord have top-2 quality, not 6th, but the problem isn’t the whole season. On the season as a whole, Feyenoord are not a sixth-placed team. The question is what happened inside it.

## Results against chances

Are Feyenoord underperforming or is this their baseline? The importance of this question is this: if the first 9 were an overperformance, the last 6 are just a return to normal. If the first 9 were real, something has gone wrong.

![rolling form](visuals/04_rolling_form.png)

If we are looking at the graph above we can see that the xG has fallen 36%. It went from 2.63 to 1.67 per match. xG against has risen by 72% from 0.86 to 1.48 per match. The difference in xG has dropped from +1.77 to +0.19.

The points per match dropped from 2.56 to 0.50, which is significant with 80%. The performances dropped, but the points dropped much faster.

![match timeline](visuals/05_match_timeline.png)

If you look at the image above, you can see that the points and xPts were quite similar for the first 9 matches. The turn is PSV away on 25 October. While the result wasn’t that bad, it was an indication that something was to go wrong.

So was the first part of the season lucky? The first place to look is finishing.

![goals vs xg](visuals/06_goals_vs_xg.png)

In the visual above we can see how the shot xG performance related to the goals.

The goals minus xG moved from +0.59 per match to -0.55 per match, indicating that the quality of the chances was there, but the conversion wasn’t anymore. Goals minus xG against moved from +0.24 to +0.43, indicating they are conceding more than the chances suggest.

When we look at the goals scored per match, Feyenoord moved from 3.44 goals scored per match to 1.33 goals scored per match. That includes one own goal in each period, which the goals minus xG numbers leave out.

![finishing league](visuals/07_finishing_league.png)

Feyenoord score +0.14 goals above xG per match, which makes them average in 10th on the table. PSV top with +0.71 and Twente is bottom with -0.31.

Feyenoord’s conversion is something to look closer at. They went from 16% conversion to 8% conversion. The percentage of shots on target also dropped from 43% to 35%.

It seemed that Feyenoord were hot in the first 9 games and cold in the last 6, but they cancel each other out. The first 9 were a bit above baseline on finishing. Finishing is one part. The better test is to take all the chances and ask what result they should have produced.

![points distribution](visuals/08_points_distribution.png)

In the distribution plot above, you can see how it looked like in the first matches and the latest matches. Method in one line: each match’s win, draw and loss probabilities combined into the exact chance of every points total.

In the first 9 matches their chances were worth 2.50 points per match (22.5 in total) and they took 23 points. There was a 61% chance of 23 points or fewer, so that was a completely normal outcome. Most likely total was 25 points.

In the last 6 matches, it changed. Their chances were worth 1.52 points per match (9 in total) and they took 3. Most likely total was around 10 and there was a 2% chance of 3 points or fewer.

The first 9 were not overperformance, the last 6, however, were a big underperformance.

![form table last6](visuals/09_form_table_last6.png)

In the image above, you can see the last 6 matches for every team. It shows points and expected points. Feyenoord got 3 points from 9.1 xPts (-6.1). They are 6th on xPts and 17th on points. Only Groningen (-5.1) and AZ (-4.9) come close.

On the opposite end we see that Heerenveen have many more points than expected (+8.9), Ajax too (+6.3) and PSV (+4.6) in the same period.

![league two periods](visuals/10_league_two_periods.png)

In the image above, you can see Feyenoord’s two halves against the league. The first 9 matches give an xG of 2.63 and xG against of 0.86, which was the best in the league, better than Twente.

The last 6 however with xG of 1.67 and xG against of 1.48, is a mid-table performance, next to Heerenveen. Right now, they measure in a season total, close to AZ.

The performances in the first 9 matches were real and on par, the last 6 however were underperformances. But the results dropped even harder than the performances. The chances got worse, but how exactly?

## The quality of the chances

There are different ways of analysing chances. We can look at the reason why there were fewer chances, but we can also look at the chances were worse. Let’s check those both.

![shot quality](visuals/11_shot_quality.png)

Feyenoord went from 20.8 shots per match to 14.2 shots per match, which is −32%. The xG per shot went from 0.13 xG to 0.12, which is hardly a change.

What’s more interesting is the level of low and high xG chances. The shots that were worth 0.30 xG or more, went from 2.33 per match to 1.17 per match, that is significant. The shots under 0.05 xG went from 30% to 40%, which is also a change into the lower quality chances.

In attack the main problem is volume. There are far fewer good shots, but the average shot is not much worse.

![chance quality](visuals/12_chance_quality.png)

In the image above you can see the shot xG for and against, match by match.

When we look at the shot xG against, it’s the other way around. xG per shot conceded went up: from 0.08 to 0.12. The 0.30+ xG shots went from 0.56 to 1.50 per match. The shot xG difference went from +1.87 per match to +0.15 per match, and that is the main difference. Feyenoord had more shot xG than the opponent in all of the first 9. In the last 6 they had less against PSV, Excelsior and Willem II.

![shots for](visuals/13_shots_for.png)

In the shot map above you can see all the shots Feyenoord had in their first 15 matches of the season split in two sections.

The shot xG per match went from 2.74 to 1.72, which is a decrease of 37%. Shots inside the box increased from 68% to 72%. They didn’t start shooting from distance. They reached shooting positions far less often.

![goalkeeping](visuals/14_goalkeeping.png)

When we look at the goals they concede, we also look at the shot-stopping abilities of goalkeepers. They have conceded 22 goals from a position of 17.8 PSxG: 4.2 more than an average goalkeeper would concede, 4th worst in the league. It’s the same rate in both periods, +0.28 per match, so it is not the cause of the turn.

![home away](visuals/15_home_away.png)

Is there a difference in home and away games? The home points per match went from 2.0 to 0.7, and away went from 3.0 to 0.3. Slight warning, there are 3 to 5 matches per bar in the visual above.

![leads dropped](visuals/16_leads_dropped.png)

Let’s have a look at the points dropped from winning positions. In the first 9 games, they led in 8 and won 7. In the last 6, they led in 3 and won none. Against Excelsior they went ahead after 2 minutes and lost 3–2. Against Heerenveen they went ahead after 25 minutes and lost 5–3. Points dropped from a lead went from 0.22 to 1.33 per match.

The first 9 games were real, in the last 6 the attack produced far fewer good shots, the defence gave away much better ones, and leads were lost. The question that follows is: did the opponents just get better?

## The strength of the opposition

Has the opposition become stronger? The obvious explanation for a dip is the fixture list: the last 6 included PSV, Ajax and Heerenveen. There are three ways to test it:

1. Where the opponents stand in the table?
2. How they played against everyone else?
3. How Feyenoord did against them compared with what those teams usually allow

![opposition strength](visuals/17_opposition_strength.png)

In this chart we see each opponent’s xG difference per match in their other league matches. The number is their current league position.

By the table, the schedule got harder:

- Average opponent position: 12.1 to 7
- Opponent points per match: 1.16 to 1.60
- Top-four opponents: 0 to 3 (PSV, Ajax, Heerenveen)

The quality of their football, barely changed: opponent’s xG difference was -0.08 and it changed to -0.06 per match.

These two things disagree with each other:

- Fortuna Sittard are 7th, but on the underlying numbers they are one of the weakest teams (−0.78 xG difference). They are the biggest overperformers in the league, 24 points from 15.0 xPts
- Heerenveen are 4th, but their xG difference is only slightly positive (+0.2)
- Excelsior (10th) and Willem II (18th) are both below average

The table makes the last six look much harder than they really were.

![schedule scatter](visuals/18_schedule_scatter.png)

In the scatterplot above, each match with opponent strength on the horizontal axis and Feyenoord’s xG difference in the match on the vertical axis.

The trend we see is that every +0.5 of opponent strength costs Feyenoord about 0.12 xG difference, which is very little. Most of the last 6 sit below the line. The exception above the line is Ajax, a match Feyenoord dominated and drew. PSV is the only match where a strong opponent clearly outplayed them. The worst performances came against the weakest teams, not the strongest.

![opponent adjusted](visuals/19_opponent_adjusted.png)

What we see here: Feyenoord’s xG minus what that opponent usually concedes; xG against minus what that opponent usually creates. Attack above the opponent’s norm: +1.00 to +0.04 per match. Defence: -0.70 to -0.09. Raw xG for: 2.63 to 1.67.

In the first 9, Feyenoord beat every opponent’s norm in attack (+0.2 to +1.8). In the last 6 they were below the norm against PSV (−0.4), Excelsior (−0.3) and Willem II (-0.8). Defensively worst against Willem II (+0.8) and Excelsior (+0.6). They were on their best against Ajax: +0.7 in attack, 1.6 xG below their norm in defence.

Against the norm of each opponent, Feyenoord went from dominant to average.

![top bottom half](visuals/20_top_bottom_half.png)

In the image above, you can see the results against the top and the bottom half of the table. Against the top half, Feyenoord went from 2.3 to 0.8 points per match. Against the bottom half, from 2.7 to zero. The two bottom-half opponents in the last 6, Excelsior and Willem II, gave Feyenoord no points at all, and in those two matches Feyenoord conceded more xG than they created. One warning: there are only 2 to 6 matches per group.

The names got bigger, but the opponents’ quality barely changed. Adjusted for each opponent, Feyenoord went from +1.00 to +0.04. The worst performances came against the weakest teams, so stronger opposition explains only a small part.

If the opponents weren’t better, did they play Feyenoord differently?

## How opponents played Feyenoord

The opponents weren’t much stronger, so the next question is whether they played Feyenoord differently. If teams had found a way to play Feyenoord, you would expect to see it in three things:

- Deeper blocks
- More pressure
- More danger from one particular phase of play

Let’s look at how the opponents defended first, and then at how they attacked.

![opponent block](visuals/21_opponent_block.png)

In the image above, you can see how high the opponents won the ball back against Feyenoord, compared with how high those same teams win it back against everyone else.

Opponents won the ball on average 12.4 metres inside their own half in the first 9, and 13.2 metres in the last 6. So slightly deeper. But compared with their own habits, they sat 2.1 metres deeper than usual in the first 9 and 1.7 metres deeper in the last 6. Teams already dropped a little against Feyenoord, and in the last 6 they actually did that slightly less. Opponents did not suddenly start parking the bus.

![possession tilt](visuals/22_possession_tilt.png)

If the block didn’t change, did Feyenoord’s share of the ball? In the chart above, you can see possession, field tilt and final-third passes in both periods.

- Possession: 54% to 61%
- Field tilt: 61% to 67%
- Final-third passes: 148 to 164 per match

Feyenoord had more of the ball and more of the territory in the last 6. At the same time, their xG went from 2.63 to 1.67 per match. More ball, less danger. The problem is what Feyenoord did with the ball, not whether they had it. We will come back to that later in the article.

![pressure](visuals/23_pressure.png)

The other way opponents could have changed things is by pressing more. In the visual above, you can see how often Feyenoord passed under pressure and how well they completed those passes.

The share of passes under pressure went from 67% to 61%, so Feyenoord were pressed less, not more. The opponents’ usual level against other teams hardly moved, from 68% to 67%. Completion under pressure went from 74% to 71%, and overall pass completion from 79% to 78%.

There was no pressing plan that knocked Feyenoord off their game, and a drop of a few percent in completion doesn’t explain the drop in results.

![phase against](visuals/24_phase_against.png)

So far we looked at how the opponents defended. Now let’s look at how they attacked. In the chart above, you can see the xG Feyenoord conceded per match, split by phase of play, with the league average as a reference.

- Settled possession: 0.30 to 0.20 (league average 0.56)
- Transitions: 0.25 to 0.70 (league average 0.54)
- Second balls: 0.18 to 0.30 (league average 0.22)
- Set pieces: 0.13 to 0.38 (league average 0.37)

Against settled possession, Feyenoord actually got better. From transitions they conceded almost three times as much, and now more than the league average. Opponents didn’t break Feyenoord down. They hurt them on the break, from loose balls and from set pieces.

![shots against](visuals/25_shots_against.png)

In the image above, you can see what all of that adds up to. Shots against went from 10.4 to 13.2 per match, and shot xG against from 0.87 to 1.57. The average shot conceded got better too, from 0.08 to 0.12 xG. Goals against went from 1.11 to 2.00 per match.

The shots worth 0.30 xG or more, which we saw earlier, went from 0.56 to 1.50 per match against Feyenoord. Opponents took more shots, and better ones.

![shots conceded map](visuals/26_shots_conceded_map.png)

In the shot map above, you can see where those shots came from. Compare the two pitches: more shots in the last 6, and more of them close to goal. This was not a run of long-range goals. Opponents got into good positions.

![set pieces](visuals/27_set_pieces.png)

Set pieces deserve their own look. In the chart above, you can see set pieces for and against in both periods.

- Set-piece goals against: 0.11 to 0.50 per match
- Set-piece xG against: 0.13 to 0.38 per match
- Set-piece goals for: 0.67 to 0.17 per match
- Set-piece xG for: 0.57 to 0.46 per match

Three of the four set-piece goals Feyenoord conceded this season came in the last 6. Put together, that is a swing of almost 0.9 goals per match from set pieces alone, in a run of three draws and three defeats.

![aerial duels](visuals/28_aerial_duels.png)

That links to the aerial duels. In the image above, you can see Feyenoord’s aerial duels in both periods. The number of aerial duels won stayed about the same, from 11.4 to 11.0 per match. But the win rate in the final third went from 59% to 49%.

Over the whole season, Feyenoord are still the best team in the air in the final third, with 55%. In the last 6, however, they went from dominant to average, exactly where set pieces and crosses are decided.

So, has the opposition become stronger? Not really. The names on the fixture list got bigger, but the underlying quality of the opponents barely changed (−0.08 to −0.06 xG difference), and adjusted for each opponent, Feyenoord went from +1.00 to +0.04.

The opponents didn’t defend differently either. There was no deeper block, there was less pressure, and Feyenoord had more of the ball. What did change is how Feyenoord were hurt: from transitions (0.25 to 0.70 xG against), from set pieces (0.13 to 0.38) and from second balls (0.18 to 0.30). Their settled defence actually got better. The leak is not the back line in shape, it is what happens when the ball is lost or dead.

The opposition didn’t get stronger, Feyenoord got more open.

If it wasn’t the opponents, was it the players? Who was on the pitch, and who was carrying the attack?

## Who played and who produced

The third question is whether Feyenoord have become too reliant on a select few. Before we look at who produced the chances, it’s important to see who was actually on the pitch.

![minutes](visuals/29_minutes.png)

In the image above, you can see the minutes of every player in every league match. Three things stand out:

- Ayase Ueda played 287 minutes in the first four matches and then left the club on a transfer
- Gaoussou Diarra played 399 minutes in the first 9 and 23 in the last 6
- Jeremiah St. Juste went from 654 minutes to 45

Tjark Ernst also lost his place in goal to Kastenmeier for the last two matches. At the same time, Javi López, Thijs Kraaijeveld and Nacho Ferri played a lot more.

![xg xa share](visuals/30_xg_xa_share.png)

In the chart above, you can see who produced Feyenoord’s shot xG plus expected assists (xA, the xG of the shots a player assisted). In the first 9 matches it was spread almost evenly: Ferri 10%, Ueda 11%, Valente 13%, Zechiël 12% and Hadj Moussa 11%. Nobody carried the team.

In the last 6, Ferri’s share doubled to 20%. Ueda, who left the club, and Diarra had 17% together, and both are gone. The top three now produce 45% of the team’s xG plus xA, against 35% before. And the team total went from 4.63 to 2.94 per match.

![player contributions](visuals/31_player_contributions.png)

In the image above, you can see the contributions per match. Ferri is the only attacker whose output went up, from 0.44 to 0.58 xG plus xA per match. Valente went from 0.59 to 0.34, Hadj Moussa from 0.49 to 0.32 and Zechiël from 0.54 to 0.42.

![per90](visuals/32_per90.png)

Numbers per match include absences and substitutions, so the chart above looks at xG plus xA per 90 minutes. The drop is still there for almost everyone:

- Valente: 0.68 to 0.35
- Hadj Moussa: 0.55 to 0.38
- Ferri: 0.84 to 0.69
- Sem Steijn: 1.49 to 0.90 (in few minutes)
- Zechiël: 0.55 to 0.60

That is an important nuance. Ferri’s share went up, but his own production per 90 went down. He isn’t carrying a bigger load because he got better. He is carrying it because there is less around him.

![concentration](visuals/33_concentration.png)

In the visual above, you can see how concentrated Feyenoord’s production is in different parts of the game. The biggest change is in shot xG: the top player had 17% of Feyenoord’s shot xG in the first 9 and 27% in the last 6. On shot assists and xA, the concentration hardly moved. So the reliance is mainly about finishing: one striker and fewer other shooters.

![contributors](visuals/34_contributors.png)

Match by match, you see the same thing. In the first 9, on average 7.6 players had at least 0.15 xG plus xA in a match. In the last 6 it is 5.8. The effective number of contributors went from 6.5 to 4.9, and the number of different shooters per match from 9.3 to 8.0.

Fewer players are involved in the chances. So who is missing?

## The missing players

Two players stand out when you look at the minutes: Ueda, who was transferred after the first four matches, and Diarra, who has barely played in the last 6. Their timing is different, though. Feyenoord’s best run came right after Ueda left: 3.00 points and 2.81 xG per match in matches 5 to 9. So his transfer didn’t cause the turn, but it did leave Feyenoord with less depth up front. Diarra and St. Juste, on the other hand, barely played in the last 6, the period in which the results turned. Let’s look at what Feyenoord lost with these players, and what that did to Ferri’s role.

![ferri share](visuals/35_ferri_share.png)

In the chart above, you can see Ferri’s share of Feyenoord’s shots and shot xG. His share of the shots went from 11% to 14%, but his share of the shot xG went from 14% to 27%. Without Ferri, the rest of the team went from 2.35 to 1.25 shot xG per match.

![absences](visuals/36_absences.png)

In the image above, you can see what these players were producing while they played. Ueda had 5.3 shots and 1.30 xG per 90 before his transfer. Diarra had 5.2 shots and 0.50 xG per 90. Those are two players who took a lot of shots from good positions. Without Ueda, Feyenoord still created 2.81 xG per match in matches 5 to 9. Once Diarra dropped out as well, that was no longer the case.

![xdanger players](visuals/37_xdanger_players.png)

It isn’t only about the final third, though. In the chart above, you can see the xDanger added per match by each player’s passes and carries.

- Valente: 0.24 to 0.07
- Mika Mármol: 0.21 to 0.15
- Hadj Moussa: 0.19 to 0.10
- Zechiël: 0.08 to −0.02

The players who moved the ball into dangerous areas are doing it far less. Read, Targhalline, Kraaijeveld and López went up, which tells you more of the progression now comes from the full-backs and the deeper midfielders.

## Player profiles

Let’s look at six players in more detail. Each profile compares the player’s first 9 matches with the last 6.

![profile ferri](visuals/38_profile_ferri.png)

In the image above, you can see Ferri’s profile. He went from 47 to 76 minutes per match. He still takes his shots close to goal, but his xG per 90 dropped from 0.74 to 0.56. He scored six goals from 3.52 xG in the first 9 and one from 2.80 xG in the last 6. In the first part of the season he finished above his chances, in the last 6 well below them.

![profile valente](visuals/39_profile_valente.png)

Valente is the biggest single change. In the first 9 he had 20 shot assists worth 2.82 xA, most of them played into the box. In the last 6 it is 10 shot assists worth 0.52 xA. His xA per 90 went from 0.36 to 0.09, while he played more minutes per match.

![profile zechiel](visuals/40_profile_zechiel.png)

Zechiël is the most stable of the regulars, and the only one whose xG plus xA per 90 went up, from 0.55 to 0.60. His xDanger added from passes and carries did drop, from 0.08 to −0.02 per match.

![profile hadj moussa](visuals/41_profile_hadj_moussa.png)

Hadj Moussa still carries the ball as often as before, from 16.3 to 16.8 final-third carries per match, but he produces less from it: 0.55 to 0.38 xG plus xA per 90, and 0.19 to 0.10 xDanger added per match.

![profile read](visuals/42_profile_read.png)

Read creates almost as much from right-back as before, from 0.35 to 0.30 xG plus xA per 90. As we will see in the next section, that says something about where Feyenoord’s attacks now go.

![profile steijn](visuals/43_profile_steijn.png)

Steijn has the best numbers per 90 of the group, but in limited minutes. His xG plus xA per 90 went from 1.49 to 0.90.

So, have Feyenoord become too reliant on a select few? Yes, but not in the way people usually mean it. Feyenoord have become more reliant on Ferri for their shots, mainly because Diarra barely played in the last 6, with Ueda already gone, and Valente’s creativity dropped. It’s not that a few players are doing too much. It’s that a lot of players are doing less.

That leads to the last question. With fewer players around the box, how did Feyenoord try to get there?

## Routes into the final third

The fourth question is whether Feyenoord have become predictable. It is the question you hear most from pundits, and it is the hardest to measure. Predictability is about variety: can an opponent know in advance where the danger will come from?

![attacking profile](visuals/44_attacking_profile.png)

In the chart above, you can see Feyenoord’s attacking metrics against the league, with the first 9 and the last 6 side by side. Over the season, Feyenoord are first in the league on through balls, second on shot assists and second on cross completion. In the last 6 almost every number is lower, except two: crosses and entries out wide.

![entry lanes](visuals/45_entry_lanes.png)

In the image above, you can see the share of Feyenoord’s final-third entries per lane.

- Wide lanes: 48% to 60%
- Half spaces: 33% to 25%
- Centre: 18% to 15%

In the first 9, less than half of the entries went wide, below the league average. In the last 6 it is 60%.

![final third entries](visuals/46_final_third_entries.png)

In absolute numbers, Feyenoord actually entered the final third more: from 52.9 to 61.0 times per match. But the extra entries all came out wide. Wide left went from 11.2 to 18.5 per match and wide right from 14.3 to 18.0. And only 26% of the entries reached the box, against 36% before.

![lane matrix](visuals/47_lane_matrix.png)

In the matrix above, you can see the routes for every match. In the first 9 the darkest cells move around: the left half space against Cambuur, the centre against NEC, the right against AZ. In the last 6 the darkest cells are almost all in the two wide rows, with 45% of the entries down the left against Ajax and 40% against Excelsior.

![route variety](visuals/48_route_variety.png)

This is my best answer to the predictability question. I measured route variety as the entropy of Feyenoord’s entries over the five lanes: 1 means perfectly spread over all five, lower means more one-sided.

In the first 9 matches, Feyenoord’s route variety was 0.988. That is higher than any team’s season in the Eredivisie, with Telstar next at 0.982. In the last 6 it went to 0.948, which would put them tenth. They went from the least predictable team in the league to an ordinary, wide-heavy team.

![flanks](visuals/49_flanks.png)

In the image above, you can see the split over the left, the centre and the right. It is not that Feyenoord became one-sided. The left went from 39% to 41% and the right from 43% to 44%. What disappeared is the middle, from 18% to 15%.

![zone14 half spaces](visuals/50_zone14_half_spaces.png)

In the chart above, you can see what that means for zone 14, the area just outside the box, and the half spaces. Feyenoord still have the ball a lot in zone 14, though less than before: from 80.7 to 62.5 actions per match. But on xDanger added in zone 14, they are last in the league over the season.

In the half spaces, receptions stayed high (39.4 to 34.8 per match, against a league average of 26.0), but the xDanger added from them went from 0.15 to 0.03. Feyenoord still find players between the lines. Those players just don’t turn and play forward anymore.

The routes changed. The next question is what that did to getting into the box.

## Getting into the box

Entering the final third is one thing, but the box is where the chances are made. So let’s look at how often, and from where, Feyenoord got there.

![box entries](visuals/51_box_entries.png)

In the image above, you can see Feyenoord’s box entries. They went from 19.1 to 15.7 per match, even though Feyenoord entered the final third more often.

![box entries origin](visuals/52_box_entries_origin.png)

In the chart above, you can see where those box entries started. The entries from wide stayed about the same, from 10.8 to 10.3 per match. The entries from the centre and the half spaces are the ones that disappeared, from 8.3 to 5.3 per match. In the first 9, 56% of box entries came from wide. In the last 6 it is 66%.

![xdanger added map](visuals/53_xdanger_added_map.png)

And out wide is exactly where it stopped working. In the map above, you can see where Feyenoord added xDanger. In the first 9 matches, the wide areas of the final third added +0.27 xDanger per match. In the last 6 that is −0.02.

![crosses](visuals/54_crosses.png)

In the image above, you can see Feyenoord’s crosses. They went from 17.2 to 19.5 crosses per match, while the completion went from 32% to 23%.

![crossing league](visuals/55_crossing_league.png)

In the league chart above, you can see crossing volume against completion for every team. Feyenoord went from the best crossing completion in the league to the bottom right: crossing a lot without much success, next to Go Ahead Eagles. More crosses, and fewer of them find a team-mate.

So Feyenoord still reach the box from wide, but those entries produce less. How did that change the way the chances were made?

## How the chances were made

The last part of the predictability question is about the final pass. Which passes created the shots, and how fast did the attacks go?

![shot assists](visuals/56_shot_assists.png)

In the image above, you can see Feyenoord’s shot assists. They went from 15.7 to 11.2 per match, and the xA from 1.89 to 1.22.

![through balls cutbacks](visuals/57_through_balls_cutbacks.png)

The biggest drop is in through balls. In the chart above, you can see Feyenoord’s through balls and cutbacks. Through balls went from 5.33 to 3.67 per match, and the xA from through balls more than halved, from 0.26 to 0.12.

![creation mix](visuals/58_creation_mix.png)

In the chart above, you can see what came before every Feyenoord shot, weighted by xG. The share of shots from crosses barely moved, from 14% to 15%. What collapsed is the ground pass: xG from ground passes went from 1.07 to 0.56 per match. So Feyenoord aren’t getting more chances from crosses. They are losing the chances that came through the middle, and the crosses can’t replace them.

![tempo](visuals/59_tempo.png)

In the image above, you can see the tempo of Feyenoord’s attacks. Open-play xG from fast attacks, possessions under 10 seconds, went from 0.31 to 0.11 per match. From long possessions over 40 seconds, it went from 0.89 to 0.45. The drop is there at every speed.

![shot origin](visuals/60_shot_origin.png)

In the chart above, you can see where Feyenoord’s shot possessions started. That didn’t change much: about 70% started in Feyenoord’s own half in both periods, and the share from regains in the final third went from 15% to 14%. So the problem isn’t where Feyenoord win the ball back, it is what happens after.

![pass direction](visuals/61_pass_direction.png)

In the image above, you can see the direction of Feyenoord’s passes in the final third. The backward share went from 19% to 22%, while the forward share stayed level. It is a small change, but it fits with everything else: more of the ball in front of the block, less of it through it.

![carries](visuals/62_carries.png)

One thing didn’t change: Feyenoord still try to take players on. In the chart above, you can see their carries and dribbles in the final third. They went from 104 to 112 per match, but the xDanger they added went from +0.13 to −0.03. The dribbles happen as often as before, just in places where they no longer hurt anyone.

So, have Feyenoord become predictable? Yes. Not because they play to one side or rely on one move, but because the variety that made them the hardest team to read in the league has gone. In the first 9 matches they could hurt you through the centre, the half spaces and both flanks. In the last 6 the centre has closed, and what is left is a lot of possession out wide and a lot of crosses into the box.

## Conclusion

I started with four questions, so let me end with them. First, the overview of everything that changed.

![what changed](visuals/63_what_changed.png)

In the image above, you can see the main numbers of this article side by side, the first 9 against the last 6. Below, you can see every match of the season so far.

![every match](visuals/64_every_match.png)

**Are Feyenoord underperforming or is this their baseline?** They are underperforming. The first 9 matches weren’t luck: the results matched the chances, and the chances were the best in the league. In the last 6 the performances dropped to mid-table, and the results dropped much further. The chance of collecting three points or fewer from those six matches was 2%.

**Has the opposition become stronger?** Not really. The names got bigger, but by the way those teams play against everyone else, the schedule barely changed. Adjusted for each opponent, Feyenoord went from +1.00 xG above the norm to +0.04. Opponents didn’t sit deeper or press harder. They gave Feyenoord the ball and hurt them in transition and from set pieces.

**Have Feyenoord become too reliant on a select few?** More reliant on Ferri, yes, but because of what is missing around him. Diarra barely played in the last 6, with Ueda already sold in the summer, Valente’s creativity dropped and the effective number of contributors went from 6.5 to 4.9. Ferri’s own output per 90 also dropped.

**Have Feyenoord become predictable?** Yes. Their route variety went from the highest in the league to tenth. 60% of their final-third entries now go wide, the centre and half spaces stopped producing, and crossing, which used to be a strength, now finds a team-mate less than a quarter of the time.

These four answers are connected. With Ueda already sold, Diarra out of the team and Valente far less influential, Feyenoord lost depth and the players who attacked the central spaces. With those spaces closed, the ball went wide. Out wide, opponents were ready. And because Feyenoord had more of the ball but did less with it, they were exposed in transition at the other end.

The positive is that the base is still there. Over the season, Feyenoord are second in the league on expected points. The question for the coming weeks is whether they can find their way back through the middle, because the wings are exactly where their opponents want them to be.

Below, you can find the definitions of all the metrics used in this article.

![definitions](visuals/65_definitions.png)

*Data: IMPECT, Eredivisie 2026–2027, 134 matches up to 6 December 2026. Model: xDanger 3.1. Analysis and visuals by Marc Lamberts, Waltzing Analytics.*
