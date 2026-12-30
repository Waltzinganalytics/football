# Imitatio, Aemulatio & Innovatio: From Schreuder to Titz for NEC

I couldn’t believe what I saw opening Twitter. Well that’s not a unique situation, but I woke up to tweets and threads where Sporting Kansas and NEC fans were beefing with each other about which city, state and country was better. The reason? Dick Schreuder will be the next head coach of Sporting Kansas City in the MLS. For many on this side of the pond it seemed like an illogical progression as it was thought that he could make the jump to the top 5 leagues or at least a top club in the next 7 leagues. Naturally they went all in about the quality of the MLS and life in the USA, but there are different factors that make sense for Schreuder to move.

Enfin. Schreuder out and I’m much more concerned with his successor at NEC: Christian Titz. I’m very excited for this appointment. It will show how Titz will fare outside of Germany, but also we will see how NEC will adapt to his style and how much it will differ from Schreuder’s NEC.

Schreuder leaves the team with a clear identity and the question is of course: what can Titz do with it? Looking at the title:

- Imitatio: what will he keep?
- Aemulatio: what will he improve?
- Innovatio: what will he add?

## Contents

- Data and methodology
- Part I: starting point
  - 2.1 What does Schreuder leave behind?
  - 2.2 Who is Christian Titz?
  - 2.3 How has his football developed?
- Part II: Imitatio
  - 3.1 Dominance
  - 3.2 The back three
  - 3.3 Defending high
  - 3.4 How close are they overall?
- Part III: Aemulatio
  - 4.1 Winning at home
  - 4.2 Defending transitions
  - 4.3 Creating and finishing
  - 4.4 Set pieces
- Part IV: Innovatio
  - 5.1 Building from the back
  - 5.2 Switches instead of crosses
  - 5.3 Which players fit?

## Data and methodology

Before we start, we have to look at the data. There are different providers I have access to: Opta, StatsBomb, Wyscout and IMPECT. For this article I have used IMPECT data as that is my go-to provider right now. The most important thing here is that I use the same data for both coaches and for every season I’m looking at. The data has been collected via the IMPECT API and the event data has been updated through 29 December 2026.

For Titz I had a look at Magdeburg 2022–2023, 2023–2024 and 2024–2025, and Hannover 96 2025–2026. That’s four full seasons and 136 league matches. For Schreuder I looked at NEC 2025–2026 and the first 17 matches of the 2026–2027 season in the Eredivisie. There is a comparison group which consists of all 2. Bundesliga teams from 2021–2022 to 2026–2027 and in the Eredivisie in 2025–2026 and 2026–2027. That’s 144 team seasons and 2131 matches, up to 20 December 2026. I have neglected Titz’s last five matches for this season, as it’s a very small sample to work with.

I’m answering three questions about Titz and NEC, which I wrote about above. To answer them I use 25 metrics for playing style: 14 in possession, 7 out of possession and 4 others:

- **Percentiles:** Every team is ranked against the other teams in the same league and season. 100 means the highest in the league.
- **Similarity:** I take the gap in percentile between two teams for every metric, average those gaps and take that away from 100%. The average team scores 63% against NEC.
- **NEC’s profile:** This is the average of Schreuder’s two seasons.
- **xG:** This is my own expected goals model derived from my xDanger model

[Introducing xDanger: one ecosystem for shot models, possession value models, and ratings](https://marclamberts.medium.com/introducing-xdanger-one-ecosystem-for-shot-models-possession-value-models-and-ratings-a00f51663a1d)

### What does Schreuder leave behind?

Before we look at Titz, we have to know what he inherits. Schreuder has been in charge of NEC in 2025–2026 and in the first half of 2026–2027, so those are the two seasons we will look at here.

![nec points race](visuals/01_nec_points_race.png)

In the image above, you can see how NEC collected their points in both seasons under Schreuder. Last season they ended up with 59 points, which got them the third place behind PSV and Feyenoord. This season they are eighth with 23 points after 17 matches, meaning that they are six points behind their own pace of last season.

![nec style ranks](visuals/02_nec_style_ranks.png)

When we look at the style metrics, there's less of a difference between the two seasons. The visual above shows where NEC rank among the 18 teams in the Eredivisie. In both seasons they are first for field tilt, first for the height of their centre-backs and second for possession.

Without the ball we see the same thing, as they are in the top three for pressing intensity, defending in the final third and winning the ball back within five seconds.

![nec pressures](visuals/03_nec_pressures.png)

I wanted to see where on the pitch that pressing happens, so I made a map of it. The brighter the spot, the more often an NEC player puts pressure on the opponent with the ball. 56% of the pressures are in the opponent's half and that is the highest share in the Eredivisie, where the average is 47%.

![eredivisie field tilt](visuals/04_eredivisie_field_tilt.png)

I have mentioned field tilt a few times now. It's the share of the final third passes in a match that a team makes, so it tells us something about where the match is played. NEC make 71% of them this season, with PSV and FC Twente both on 69%, and Ajax and Feyenoord on 62%.

In the table it looks different, as they are eighth there with 23 points from 17 matches.

![nec zones vs league](visuals/05_nec_zones_vs_league.png)

Field tilt only tells us that they are in the final third a lot, but not where exactly. That's what the map above is for: orange means that NEC have more of the ball there than the average team and blue means that they have less.

Almost everything in the opponent's half is orange, mostly on the sides, and the left is the strongest one. That also comes back in their crosses, as they cross 22 times per match this season, which is the third most in the league.

![nec pass network](visuals/06_nec_pass_network.png)

Then we have the pass network. Fonville and Storm are both centre-backs, but on average they play around the halfway line. The strongest connection in the whole team is on the right between the centre-back and the wing-back, who find each other 21 times per match.

![nec style profile](visuals/07_nec_style_profile.png)

Above you see all of those metrics together in one profile. NEC score high for wide attacks and pressing, and they score low for passes in their own third.

![eredivisie xg for against](visuals/08_eredivisie_xg_for_against.png)

That's how they play, but what do they get out of it in terms of chances? In the image above, you can see the expected goals that every team created and allowed per match, and the arrow shows how NEC moved from last season to this season.

- **Created:** 1.89 xG per match last season, and 1.83 this season.
- **Allowed:** 1.51 xG per match last season, and 1.70 this season.

If we compare those two, most of the change is in the chances they allow. NEC went from slightly below the league average to slightly above it.

![xg trend](visuals/09_xg_trend.png)

It also depends on which part of the season you look at. Around the start they created almost three xG per match over a run of six matches, but between the sixth and the eleventh match they allowed more than they created. In the last six matches before the winter break they were at 1.86 created and 1.64 allowed.

![shots conceded](visuals/10_shots_conceded.png)

That's not because they concede more shots, as that number went from 10.6 to 10.4 per match. The shots they do concede are worth more though: the xG per shot went from 0.14 to 0.16, and opponents now get 1.6 chances of 0.30 xG or more per match, where that was 1.3 last season.

On the other side of the pitch NEC score less. Last season they scored 75 goals from about 64 xG, and that's without the two own goals by opponents. This season they have 28 goals from about 31 xG, so they went from scoring above their xG to scoring slightly below it.

We can split that up by player as well, to see who gets those chances and what they do with them.

![nec scorers](visuals/11_nec_scorers.png)

Tjaronn Chery gets the most chances with 5.6 xG from 35 shots, and he has scored four goals. Bryan Linssen has scored four as well, but from 3.6 xG. In third we find a wing-back: Clement Bischoff with 2.9 xG and three goals.

After those three it's divided over a lot of players. There are ten players with more than 1.5 xG and nobody has scored more than four goals. Of those ten, Linssen, Bischoff, Tadić, Kers and Monteiro scored more than their xG, whilst the other five scored less.

Next to who scores, I also had a look at when they score and concede.

![goals per 15](visuals/12_goals_per_15.png)

The bars going up are the goals they scored per 15 minutes and the bars going down are the ones they conceded. Last season NEC scored 46 of their 75 goals after half-time, with 17 of those in the last 15 minutes. They conceded 17 goals in the last 15 minutes of the first half, which is almost a third of the total, and then another 11 in the first 15 minutes after the break.

This season we don't see those peaks anymore. They score four or five goals in every block of 15 minutes and concede between two and six, with those six out of 25 coming between the 61st and the 75th minute.

All in all, Schreuder leaves a team that has a lot of the ball, presses high and plays most of its matches in the opponent's half, but also a team that allows more xG than a year ago and scores fewer goals from about the same xG.

That's the team Titz gets, so let's have a look at the data of his own teams.

### Who is Christian Titz?

I'm not going to walk you through his whole career, as this article is about what his teams do on the pitch. What I do have is four full seasons in the 2. Bundesliga: three with 1. FC Magdeburg and one with Hannover 96.

The first thing I wanted to know is how those seasons went in terms of results.

![titz results grid](visuals/13_titz_results_grid.png)

Every block in the image above is a match, 136 in total. You can see that the number of defeats goes down every season, from 15 to 14 with Magdeburg, then to 9 and to 6 with Hannover. There are also a lot of draws in there, 41 in total.

![possession with without titz](visuals/14_possession_with_without_titz.png)

To get an idea of what he changes at a club, I looked at the possession of Magdeburg and Hannover per season. Orange is with Titz and blue is without him.

Hannover had 49% possession in the season before he arrived, 57% with him and 50% in the 11 matches after he left. For Magdeburg I can only look at what happened after him, and they went from 58% in his last season to 55% in the season after that and 53% now.

Of course players and opponents change as well, so this doesn't tell us how much of it comes from the coach. But we do see the same pattern at both clubs.

![titz points race](visuals/15_titz_points_race.png)

Going back to the results, this is what the four seasons look like in points:

- **Magdeburg 2022/23:** 43 points and 11th place.
- **Magdeburg 2023/24:** 38 points and 14th place.
- **Magdeburg 2024/25:** 53 points and fifth place.
- **Hannover 2025/26:** 60 points and fourth place.

In his first two seasons his teams had more of the ball than anyone else in the league, and still they finished in the bottom half. In the two seasons after that they finished in the top five.

![titz xg for against](visuals/16_titz_xg_for_against.png)

What changed in between? For that I used the expected goals again. The dots are all the 2. Bundesliga teams with what they created and allowed per match, and the line follows Titz from season to season.

In 2022/23, Magdeburg created 1.45 xG per match and allowed 1.94, which was the most in the league. Three years later his Hannover created 2.01, more than any other team, and allowed 1.17. The xG against went down every season, while the xG for went down to 1.39 in 2023/24 first, and after that went up two seasons in a row.

Hannover is a different club with a different squad of course, so we can't compare those seasons one on one.

Season averages also hide a lot, so I have put all 136 matches in a row to see when it changed.

![titz xg trend](visuals/17_titz_xg_trend.png)

Every point on the line is the average of the last ten matches. In his first ten matches Magdeburg created 1.52 xG per match and allowed 2.44, and it never got higher than that 2.44 in the four seasons. From the 86th match on, his teams created more than they allowed in every stretch of ten matches, with the last two of 2024/25 as the only exceptions.

With Hannover the line for xG created stayed above the other one for the whole season. The difference was the biggest around the 22nd match, with 2.33 xG created and 1.04 allowed. When we look at single matches, they had more xG than the opponent in 27 of the 34, while with Magdeburg he had 10, 17 and 17 of those.

![hannover before after](visuals/18_hannover_before_after.png)

Now, this season went differently. Hannover took four points from the first five matches with Titz, and 18 points from the 11 matches after he left.

Three of the four matches that he didn't win were draws or decided by a single goal. One small warning here: five matches is a very small sample.

Magdeburg finished 14th in their first season without him, but right now they are second.

So, who is Christian Titz? If we go by the data, he's a coach whose teams have a lot of the ball. Both clubs had more of it with him than without him, and that was also the case in the seasons with fewer points. His last two teams also created more xG than his first two.

At Hannover he took over a team that had 49% possession in the season before, while NEC were second in the league for possession in both seasons. And his teams of 2022 don't play the same way as his teams of now, so that's what I want to look at next.

### How has his football developed?

![titz development](visuals/19_titz_development.png)

I have picked six metrics to show how his teams changed over the four full seasons. The dashed line in the image above is NEC this season, so you can compare them with it straight away.

- **Defending in the final third:** from 9% of all defensive actions to 16%.
- **Height of defending:** from 34 to 40 metres from his own goal.
- **Shots allowed from transitions:** from 5.2 to 3.7 per match.
- **Crosses:** from 11 to 16 per match.
- **Shots from inside the box:** from 55% to 72% of all shots.
- **Back three:** from 23% to 97% of the time.

If you follow the lines you see that almost all of them go towards NEC. On these metrics his Hannover were a lot closer to Schreuder's NEC than his Magdeburg of 2022.

Six lines don't show you what it looks like on the pitch, so let's go through a few of them, starting with the shots.

![titz shots](visuals/20_titz_shots.png)

Every dot is a shot by one of his teams and the orange ones are goals. In terms of volume there isn't much of a change, with 12.5 to 13.6 shots per match, but they do shoot from different places. In the first season 55% of the shots came from inside the box, and that went to 60%, 63% and 72% with Hannover. The xG per shot went from 0.11 to 0.15.

We can do the same for the shots of their opponents:

![titz shots conceded](visuals/21_titz_shots_conceded.png)

With these the volume did change. His teams allowed 14.7 shots per match in 2022/23, and after that 13.4, 12.8 and 12.5. The share from inside the box went up first, from 67% to 71%, and then down to 60% in the last season. The xG per shot against went from 0.13 to 0.09.

If they allow fewer shots, are they also defending in different places? That's what the next maps are for.

![titz defending](visuals/22_titz_defending.png)

The maps show in which zones his teams defend more or less than the average team in the same season. In 2022/23, 25% of their defensive actions were in the opponent's half, which made them 16th in the league. After that they had 27% (15th), 32% (ninth) and 34% with Hannover (sixth), so they went from below the league average to above it in four seasons.

![titz goals for against](visuals/23_titz_goals_for_against.png)

And to finish this part, the goals. His teams scored 48, 46, 64 and 60 goals in those four seasons and conceded 55, 54, 52 and 44.

So, how has his football developed? His teams still have a lot of the ball, but they defend higher up the pitch now, they take more of their shots inside the box and they allow fewer shots from transitions. With that in mind we can go to the first of the three terms.

## Imitatio: what will he keep?

Titz takes over in the middle of a season, so before we talk about any changes I want to know what the two teams already have in common.

### Dominance

![possession field tilt](visuals/24_possession_field_tilt.png)

Let's start with having the ball. The scatterplot above shows possession and field tilt for every team in both leagues. The teams of both coaches are all on the right side of it, as they always have more of the ball than their opponents.

There is a difference in where they have it. NEC have about the same possession as Titz's teams, but their field tilt is 67% and 71% while his teams are between 54% and 58%, meaning that NEC have the ball closer to the opponent's goal.

![final third entries](visuals/25_final_third_entries.png)

NEC also get there more often. They reach the final third 53 times per match and Hannover did that 41 times, which was still the most in the 2. Bundesliga. Both teams mainly go through the sides, with only 14% and 16% of the entries going through the centre.

Getting into the final third is one thing, but the next step is getting into the box.

![box entries](visuals/26_box_entries.png)

Here you see every completed pass, cross and dribble into the box without set pieces, over 17 matches for each team. NEC do this 16.6 times per match and Hannover 12.2 times.

They don't do it in the same way. Of Hannover's entries 44% are dribbles and 46% are passes, and for NEC that's 33% dribbles and 56% passes. The share of completed crosses is the same for both with 11%.

### The back three

![back three](visuals/27_back_three.png)

Both coaches play with three centre-backs, or five defenders if you like. NEC did that for 96% of the time last season and 99% this season. Titz moved towards it over the years, from 23% to 48%, 90% and 97%.

He started with a back four in Magdeburg and ended up with the same shape as NEC.

![average positions](visuals/28_average_positions.png)

The same shape doesn't mean the same positions though. NEC's outer centre-backs play 9 to 14 metres higher than Hannover's did, and for the wing-backs it's 13 to 15 metres. Titz's forwards also stay wide, while Tadić and Chery come inside more often. I'll come back to those two later.

For the wing-backs I wanted to look a bit closer, as they play the same role in both teams.

![wingbacks](visuals/29_wingbacks.png)

In the image above, you can see all the touches of the wing-backs, with Hannover in orange and NEC in blue. Bischoff has 70% of his touches in the final third and Adam Tahaui 65%, whereas for Hannover it was 33% for Maurice Neubauer on the left and 42% for Hayate Matsuda on the right.

If we take the two on the left, Bischoff is on average 75 metres from his own goal when he touches the ball and Neubauer 58 metres. Only 15% of Bischoff's touches are in his own half, and for Neubauer it was 40%.

### Defending high

![defending zones](visuals/30_defending_zones.png)

We have already seen that NEC press high, so how does that compare with Hannover? In the image above, you can see where both teams defend compared with the average team in their own league. Orange means more defensive actions than average and blue means fewer.

NEC have more defensive actions than average high up the pitch and fewer around their own box. Hannover show the same pattern, but the differences are smaller. They were third in the 2. Bundesliga for defending in the final third.

![regains](visuals/31_regains.png)

We can also look at where they win the ball back. NEC do that 24 times per match in the final third and Hannover did it 17 times. For both it's spread over the whole width of the pitch.

In the first part I showed the pressures of NEC, and here you have them next to Hannover's.

![pressures both](visuals/32_pressures_both.png)

51% of Hannover's pressures were in the opponent's half. That's the fifth highest share in the 2. Bundesliga, where the average is 48%. NEC's 56% is the highest in the Eredivisie. Per match Hannover had 153 pressures and NEC have 165.

What they have in common is the brightest spot on the map, which is right in front of the opponent's goal for both.

In short, both teams defend high compared with their league, and NEC do it more than Hannover did.

### How close are they overall?

![similarity to nec 2025-2027 scatter](visuals/33_similarity_to_nec_2025-2027_scatter.png)

We have now looked at a few parts of the game, but I also wanted to put one number on all of it. In the image above, you can see how similar every team is to NEC, with in possession on the horizontal axis and out of possession on the vertical axis. The dashed lines are the averages of all the other teams.

- **Hannover 2025/26:** 73.6% overall, 69% in possession and 86% out of possession.
- **Magdeburg 2024/25:** 73.4% overall, 74% in possession and 74% out of possession.
- **Magdeburg 2023/24:** 67.8% overall.
- **Magdeburg 2022/23:** 65.9% overall.

So with every season his teams looked a bit more like NEC, from 65.9% to 73.6%.

![similarity to nec 2025-2027 top15](visuals/34_similarity_to_nec_2025-2027_top15.png)

I also looked it up the other way around: which 15 team seasons look most like NEC? None of Titz's teams are in there, as Hannover 2025/26 are 38th of 142. You do see a Hannover team from 2023/24 in the list, but that was before he arrived.

So, what will he keep? The dominance, the back three and the high defending are the parts where both teams already look alike. Without the ball Hannover were 86% similar to NEC, and with the ball 69%.

## Aemulatio: what will he improve?

In this part I look at the numbers where NEC are lower than last season or below the league average, and I put the numbers of Titz's teams next to them.

### Winning at home

![nec home away results](visuals/35_nec_home_away_results.png)

NEC have played nine home matches and took seven points from them, with the first home win only coming in the last match before the winter break. Away from home they took 16 points from eight matches.

They did play Feyenoord, PSV and FC Twente at home, but the other matches without a win were against Telstar, Excelsior, Go Ahead Eagles, Fortuna Sittard and FC Groningen.

It's not that they don't have the ball in those matches. They have 73% field tilt at home and take 16.6 shots per match against 10.1 for their opponents, but they score 1.44 goals per match and concede 1.89.

To see what's behind that, I have split all the shots into home and away.

![nec home away shots](visuals/36_nec_home_away_shots.png)

NEC's shots are on the left and the shots of their opponents are on the right, with the home matches at the top. At home NEC create 1.85 xG per match and allow 1.63, and away from home it's 1.81 and 1.78. So based on the chances they do slightly better at home, while they took more points away.

When we look at the goals we see where that difference comes from. In Nijmegen they scored 13 goals from about 17 xG, and away from home 15 from about 14.5. Their opponents scored 16 from about 15 xG in Nijmegen and only nine from about 14 in the away matches, own goals not included.

![nec titz points home away](visuals/37_nec_titz_points_home_away.png)

Is that different with Titz? The image above has the points per match at home and away for both coaches. In his two seasons with the most points his teams also took more points away: 1.82 against 1.29 with Magdeburg, and 1.94 against 1.59 with Hannover. That 1.59 is about twice what NEC have at home now.

### Defending transitions

![nec goals conceded phase](visuals/38_nec_goals_conceded_phase.png)

In the image above, you can see how they concede their goals, and in both seasons most of them come from transitions: 24 of 53 last season and 11 of 25 this season, own goals not included. That's almost half of everything they concede.

It made me wonder where those transitions start, so I looked at where they lose the ball.

![nec transition map](visuals/39_nec_transition_map.png)

Every dot in this map is a moment where NEC lost the ball and the opponent had a shot from the transition after that. The orange ones became goals.

If we only take the 35 goals, 19 of them started with a loss in the opponent's half, and 14 of those were in the final third. For the other 16 they lost the ball in their own half.

![transition shots allowed](visuals/40_transition_shots_allowed.png)

For Titz's teams this has changed a lot over the years. In his first two seasons Magdeburg allowed more shots from transitions than any other team in the league, but it went down every season and Hannover were just below the league average with 3.7. NEC went in the other direction, from 4.0 to 4.9 per match.

I made the same map for Hannover, to see if there's a difference in where those shots start.

![transitions both](visuals/41_transitions_both.png)

Over 17 matches for each team, Hannover allowed 70 shots from transitions and conceded six goals from them. For NEC it's 84 shots and 11 goals.

Of the shots that NEC allow, 48% start with a loss in the opponent's half and 30% in the final third, where Hannover had 43% and 24%. When they lose it in their own third it's almost the same, with 31% for Hannover and 30% for NEC.

So over the years Titz's teams allowed fewer and fewer of these shots, while NEC allow more of them than a year ago.

### Creating and finishing

![goals vs xg](visuals/42_goals_vs_xg.png)

I already mentioned the finishing of NEC, and in the image above you can see it for every Eredivisie team. Last season they scored 2.21 goals per match from 1.89 xG, and this season they score 1.65 goals from 1.83 xG.

That tells us how many chances they get, but not what kind of chances. For that we need the shot maps.

![shot maps](visuals/43_shot_maps.png)

NEC take 15.4 shots per match and Hannover took 13.6, so NEC shoot more often. Hannover, however, took 72% of their shots from inside the box and NEC 66%, and that also shows in the xG per shot: 0.15 for Hannover and 0.12 for NEC.

If you add it all up, Hannover created 2.01 xG per match with fewer shots, and NEC create 1.83.

One step before the shot is the pass that leads to it, so I had a look at that as well.

![last pass](visuals/44_last_pass.png)

Every arrow is a pass after which the receiver took a shot. I left out corners, free kicks and throw-ins. NEC have 9.7 of those per match and Hannover had 7.7 in these 17 matches, but 21 of Hannover's passes led to a goal and for NEC it's 12.

About a quarter of them come from the sides, 24% for Hannover and 22% for NEC. At NEC it's Tadić who has the most with 20, followed by Bischoff with 17 and Chery with 15. At Hannover it was Yokota with 16.

### Set pieces

The last part of this section is about set pieces. The image shows how much xG both coaches got out of them, and how much their teams allowed.

![set pieces](visuals/45_set_pieces.png)

In his first two seasons Titz's Magdeburg created the least xG from set pieces in the whole league, and in the first one they also allowed the most. With Hannover that was different, as they were fifth in the league for creating and around the average for allowing.

NEC were sixth in the Eredivisie for xG from set pieces last season and they are sixth again this season, while they allow a bit less than a year ago. Without penalties they scored 16 goals from set pieces last season and six so far this season.

![corners](visuals/46_corners.png)

Most of those set pieces are corners, so where do they end up? The majority goes to the area around the six-yard box and some are played short. Of the corners from the right, 43% led to a shot within ten seconds, and from the left it's 30%. Tjaronn Chery took 119 of these 308 corners, more than anyone else.

Keep in mind that this is from two seasons of data, so it's a small sample.

This is the same map for Hannover under Titz:

![hannover corners](visuals/47_hannover_corners.png)

They had 201 corners in 34 matches, and 28% of the ones from the left and 33% of the ones from the right led to a shot within ten seconds. Together that's 31%, while NEC are at 36% over the two seasons.

Most of the corners from the left were taken by Enzo Leopold, 67 of the 87, and from the right it was Neubauer with 71 of the 114.

So, what will he improve? The numbers that stand out for NEC are the home results, the transitions and the xG per shot. If we put Titz's own teams next to that, they allowed fewer shots from transitions every season and took more of their shots inside the box. At home it's a different story, because his teams took fewer points there than away in his last two seasons.

## Innovatio: what will he add?

We have looked at what both teams share and at the numbers that dropped. This last part is about the things that Titz's teams do and Schreuder's NEC don't do, or a lot less.

![titz vs schreuder style gap](visuals/48_titz_vs_schreuder_style_gap.png)

I have put all 25 metrics in one image, with Titz's average in orange and NEC in blue. At the top you find the things that Titz's teams do more and at the bottom the things that Schreuder's NEC do more. The biggest differences are in the build-up.

### Building from the back

![goal kicks map](visuals/49_goal_kicks_map.png)

The build-up starts with the goal kicks. In the image above you can see where they end, with the short ones in orange. NEC played 43% of them short last season and 47% this season, which is just below the average of the Eredivisie. Titz's teams were always in the top three of their league, with 68% to 82%.

But playing it short only says something about the first pass, so I also looked at what happens in the 20 seconds after it.

![goal kick after](visuals/50_goal_kick_after.png)

The bars show how often a team has the ball in the opponent's half or in the final third within those 20 seconds. After a short goal kick, Hannover got to the opponent's half 38% of the time and NEC 35%, and for the final third it's 15% and 18%.

After a long one the numbers are higher, 62% for Hannover and 82% for NEC, but that's also because the ball often lands there already. To give you an idea of the samples: Hannover took 206 goal kicks in 34 matches and 169 of them were short, and NEC have 108 in 17 matches with 51 short ones.

![hannover pass network](visuals/51_hannover_pass_network.png)

After the goal kick Titz's teams also pass more in their own third. Hannover made 108 passes per match there in settled possession and NEC make 72. In the pass network you can see that most of those passes go between Noll, Okon, Tomiak and Ghita. For Källman up front, there isn't a single role he shares four passes per match with.

With that many passes at the back you might expect Hannover to play more sideways and backwards, so I checked the direction of the passes.

![pass directions](visuals/52_pass_directions.png)

It turns out to be almost the same. Hannover played 24% of their passes forward, 58% sideways and 18% back, and for NEC it's 23%, 59% and 18%. Hannover's passes are a bit longer, with a median of 16 metres against 14 for NEC, and they completed more of them in settled possession: 268 per match against 237.

Passing isn't the only way to bring the ball forward, so I also mapped the dribbles.

![carries](visuals/53_carries.png)

These are the dribbles that bring the ball at least ten metres closer to the goal. In volume there's hardly a difference, with 32.6 per match for Hannover and 32.1 for NEC, but Hannover started them deeper: 58% of them began in their own half, and at NEC that's 50%.

At NEC it's Bischoff again with 70 of them in 17 matches, followed by Fonville with 46, and he's a centre-back. At Hannover it was Elias Saad with 65 and Yokota with 54.

![titz hannover 96 25-26 overview](visuals/54_titz_hannover_96_25-26_overview.png)

This is the profile of Titz's Hannover, made in the same way as the one of NEC earlier in this article. When we put them next to each other, the big difference is deep circulation on the right side at the top, and those are exactly the passes in the own third that I just talked about.

For NEC that's at the other end of the profile, as you could see in the first part.

### Switches instead of crosses

![switches map](visuals/55_switches_map.png)

The second thing his teams do more is switching the play. Every line in the image above is a switch, over 17 matches for each team. Titz's teams made between 13 and 19 of them per match, and NEC only six and seven. With crosses it's the other way around, as NEC have 20 and 22 per match and Titz's teams 11 to 17.

Both teams mainly go through the sides, as we saw with the entries, but NEC cross from there more often and Titz's teams move the ball to the other side more often.

![crosses map](visuals/56_crosses_map.png)

When they do cross, there's no difference in how many arrive, because both teams completed 23% of them. NEC cross 22 times per match, against 15 for Hannover in these 17 matches.

In completed crosses that's about five per match for NEC, and between three and four for Hannover.

### Which players fit?

In the end it's the players who have to do all of this, so in this last part I look at the NEC players on those same points, starting at the back.

![own third players](visuals/57_own_third_players.png)

In the image above, you can see the pass completion in the own third for every player with at least 40 of those passes. The centre-backs Tobias Storm (92%), Ahmetcan Kaplan (88%) and Deveron Fonville (86%) all complete more than 85%.

![forward passes](visuals/58_forward_passes.png)

Completing a pass at the back doesn't mean that you get any further, so this map only has the passes that bring the ball at least ten metres closer to the goal. The three centre-backs are close to each other with nine or ten of those per 100 passes, and Darko Nejašmić has 14.

For the goalkeeper the numbers are lower. Gonzalo Crettaz completed 58% of his passes in the own third. If we take all passes, NEC's goalkeepers are at 61% this season, while Titz's goalkeepers were between 78% and 88%. Crettaz also plays long more often, so we can't compare those numbers one on one.

![goalkeepers](visuals/59_goalkeepers.png)

That's why I have split the short and the long passes, and put him next to Nahuel Noll, who was Titz's goalkeeper at Hannover. About half of Crettaz's passes are long and for Noll it's 35%. On the short ones there's hardly a difference, with 98% for Crettaz and 97% for Noll. Of the long balls, 27% arrive for Crettaz and 45% for Noll.

![switch players](visuals/60_switch_players.png)

Then the switches. After Crettaz it's Darko Nejašmić and Kaplan who do it the most in this team, with 2.6 and 2.3 per 100 passes, so we are talking about small numbers.

In midfield I compared two players from each team, to see where they get on the ball.

![midfielders](visuals/61_midfielders.png)

Leopold had 54% of his touches in his own half and Noel Aseko 41%. At NEC it's 44% for Nejašmić and 35% for Noé Lebreton.

In the final third it's the other way around, with 36% for Lebreton and 34% for Aseko, and then 23% for Nejašmić and 18% for Leopold. In both teams there's one midfielder who plays deeper and one who plays higher.

![forwards touches](visuals/62_forwards_touches.png)

I said I would come back to the forwards. At Hannover, Daisuke Yokota and Jannik Rochelt had around two thirds of their touches on the sides, whilst for Chery and Tadić it's 45% and 46%.

That means that NEC's forwards are more often in the centre than Titz's forwards were at Hannover.

So, what will he add? Short goal kicks, passes in the own third and switches of play are the things that his teams did and NEC do less. When we look at the players, the biggest difference is in the passing of the goalkeepers.

---

Published on Medium: [Imitatio, Aemulatio & Innovatio: From Schreuder to Titz for NEC](https://marclamberts.medium.com/imitatio-aemulatio-innovatio-from-schreuder-to-titz-for-nec-dc601e9c50cb)
