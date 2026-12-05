# Box relief: modelling expected clearances and the importance of where you clear the ball to

*Marc Lamberts, Waltzing Analytics. Also published on [Medium](https://marclamberts.medium.com).*

I'm still the worst at writing a proper intro, so without further ado: let's talk about clearances in football. I've been thinking about this non-stop for a few good weeks now and I want to talk about clearances and how they relieve pressure on the defensive sides. I do realise that's another probabilistic model accompanied with a value model, but it is what it is. It's December after all.

I think it was the rugby union world cup in 2015, watching the match between England and Wales, which completely transformed my way of thinking of events/actions in a game. What if we don't only take actions to contribute or prevent conceding goals, but look at more distinct outcomes? Kicking the ball far, long and out, to relieve pressure on the defence and be able to regroup, that's what I'm looking at.

11 years later, I've created a model for football that measures the expected clearance after an open play cross and which measures the complementary relief in pressure if the clearance is well handled. In this article, I will explain the details of this model and how it can be used.

## Contents

1. Data representation
2. Theoretical framework
3. Methods (3.1 to 3.8)
4. Results (4.1 to 4.6)
5. Discussion
6. Limitations
7. Conclusion

## 1. Data representation

The data in this research is from Opta/StatsPerform. The data was collected via their API on December 4th, 2026. The data is event data, which means that the data is positional XY-data which only focuses on on-ball data. Off-ball data comes from other providers, but is not used in this research.

The data I have pulled is data on the Eredivisie seasons 2024–2025, 2025–2026 and 2026–2027. The same goes for the Dutch Eerste Divisie, the Belgian Jupiler Pro League and the Belgian Challenger Pro League.

I enjoy working with raw data as it gives me the freedom to build everything myself rather than work with pre-built metrics and models. This is also what I am going to do.

## 2. Theoretical framework

Nothing in xClearance comes out of thin air. It stands on the shoulders of giants, mainly three strands of football analytics.

Possession value. Every moment of possession carries a probability of scoring or conceding, and an action is worth the change it causes in that probability. Rudd (2011) framed possession as a Markov chain, Singh's Expected Threat (2018) made the idea popular, Decroos et al. (2019) generalised it with VAEP, and Fernández, Bornn and Cervone (2019) built it on tracking data. These models already value clearances, but only implicitly. A clearance is a strange action. It's made under pressure, it gives the ball away on purpose, and whether it worked depends on the few seconds after it. A model built just for clearances can ask a narrower question, and give an answer you can explain to a coach.

Measuring defending. The best defending often leaves no event at all, and counting tackles and clearances rewards players who are busy, which can simply mean they're exposed. xClearance doesn't solve that. It picks one very common situation where an event does exist, and judges it by what follows. That's where the rugby comes in. A kick to touch is judged by what it buys the defence, and nobody asks whether it found a teammate. I wanted to judge a clearance the same way, by the time it buys, and I call that relief.

Noisy outcomes. A yes/no outcome over a few dozen attempts per player is noisy. The usual answer is to shrink small samples towards the average (Efron and Morris, 1975). The check that often gets skipped is reliability, where you split each player's attempts in two and see whether one half predicts the other (Spearman, 1910; Brown, 1910). I do both. I also borrow distillation from machine learning (Hinton, Vinyals and Dean, 2015), Glicko-2 ratings from chess (Glickman, 2012) and LightGBM for every model (Ke et al., 2017).

That leaves two research questions. First, how much of a clearance's outcome is decided by the situation, and how much by where the ball is sent? Second, is clearing well a stable individual skill, or is a leaderboard just a list of lucky weeks?

## 3. Methods

For every clearance, I make two forecasts of relief, one before the ball is struck and one after it lands. The difference between them is the value the defender added by choosing where to send it.

![Five forecasts along the life of one clearance](visuals/article/01_model_timeline.png)

In the image above you can see the five models on one timeline. Delivery danger forecasts from the cross, the situation model at the strike and the execution model once the ball lands. The second-ball and shot models look further ahead, to the first controlled action within 12 seconds and any opponent shot within 25.

### 3.1 The decomposition

Did a clearance work? The simple test is whether the defending team got ten seconds without a shot, a box entry, a corner or a set piece in its own third. The problem is that this answer mixes three things. There's the situation the defender was given, there's the decision and the strike itself, and there's what happened next, like the second ball, the bounce or the opponent's choices.

xClearance separates them with two snapshots. The first is taken at the strike. The model knows the situation (ball position, type of cross, pressure, score, minute) but not where the ball went, and it asks how often a clearance from here brings relief. The second is taken once the ball lands, and asks how often a clearance from here, sent there, brings relief. With R the outcome, S the situation and X the execution, that gives:

```
pre  = P(R = 1 | S)
post = P(R = 1 | S, X)
```

Together they split every outcome into three parts:

```
R = pre + (post − pre) + (R − post)
    situation + execution + what happened next
```

The defender inherited the situation, so they get no credit for it. Execution is what the landing spot added or cost, and it's the closest event data gets to measuring the decision. What happened next is mostly noise. Each player gets two values out of this. Relief above expected (R − pre) judges the whole clearance, luck included, and execution (post − pre) isolates the decision. There's also a built-in check. If the models are right, execution should average zero in every situation, and I test that in 4.2.

![Two clearances from the same situation](visuals/article/02_decomposition.png)

The image above shows two real clearances from the same situation, both with a 77% situation forecast. The first goes 32 metres wide left, the forecast rises to 93% (+16 execution), relief follows and it ends on +23. The second goes 15 metres into the centre, the forecast drops to 57% (−20), no relief follows and it ends on −77. Only 20 of those 77 points are down to the defender's choice. The other 57 are what a highlight reel remembers, but the defender had very little control over them, and that's exactly the part I want to keep out of their rating.

### 3.2 Features

The situation model has 38 features, which I've grouped into five families. The first is where the clearance starts. The second is the delivery, so where it came from, what type it was, whether it was a cutback or came from the byline, and how dangerous it was. The third is the contact itself: whether the defender got there first, whether it was a header, whether an opponent challenged and whether the goalkeeper was involved. Then there are pressure proxies, such as recent opponent touches, shots and deliveries, and finally the context, meaning the score, the minute, the venue, the competition and team priors from earlier matches.

The execution model adds 15 features. Thirteen of them describe the landing spot, so where the ball landed, how far it went, which lane it ended up in, whether it went out of play and whether it went back to the side of the cross. The last two are team priors for second balls.

![What each relief model leans on](visuals/article/03_feature_groups.png)

In the image above you can see how differently the two models use them. Before the strike the weight is spread out, with the delivery and the start location taking about a third each. Once the landing features are in, they take 78% of the split gain. That gap between the two models comes back in almost every result later on.

### 3.3 Learning and validation

All five models are LightGBM classifiers, and the validation is built around one rule. No prediction for a clearance may come from a model that has seen that match. In practice, matches are split into five folds that every model shares, early stopping uses an inner 15% hold-out, and delivery danger is scored out of fold before it feeds the clearance models.

![Every forecast comes from a model that never saw the match](visuals/article/04_folds.png)

In the image above you can see the scheme. The results are stable across folds, with the execution model's AUC between 0.699 and 0.721 and the situation model's between 0.565 and 0.593. An earlier version of my pipeline broke two of these rules, and fixing them cost about 0.005 AUC everywhere. That's a small drop, but I'd rather report the honest number.

### 3.4 Team priors without leakage

Team strength enters the models as priors, and they only use matches played before the clearance. For a team with s successes in n earlier clearances, against a league mean m, the prior is (s + k·m) / (n + k), with k = 25. I use priors for delivery threat, relief and second balls, both for and against, and past shot rates for the shot model. In the image below you can see each team's raw relief rate against its prior. Teams with a full season of data sit on the diagonal, so the prior mostly matters for small samples, like promoted teams, which get pulled towards the 62.6% league average.

![Small team samples are pulled towards the league average](visuals/article/05_team_priors.png)

### 3.5 Distilling the situation model

The situation model has the hardest job, and when I trained it on the raw outcome it only reached an AUC of 0.571. The fix was already in the decomposition. Pre is the average of post, so the situation model can learn from the execution model's probabilities instead of from 0s and 1s. The expected value stays the same, but the target is far less noisy.

![Training on probabilities instead of 0s and 1s](visuals/article/06_distillation.png)

The image above shows the difference. The hard labels pile up on two values, while the execution forecast spreads the same average out. (The small cluster near zero is balls cleared over our own goal line, which the model knows will give away a corner.) The training probabilities come from a nested cross-validation, so nothing leaks. Distillation lifted the AUC to 0.579, and it also made execution average zero in every starting zone.

### 3.6 The 25-second shot model

The shot model is trained on all 27,282 box clearances but evaluated only on the qualifying ones. The image below shows why.

![Clearances that stay in the box still teach the shot model](visuals/article/07_shot_model.png)

Clearances that don't qualify but land 18 to 30 metres out behave much like qualifying ones (a shot 23% and 18% of the time, against 28% and 22%), so they teach the model something useful. A match-level bootstrap puts the log-loss gain between 0.0003 and 0.0020. It's a small gain, but it's reliably above zero.

### 3.7 The Markov chain

For the Markov chain, the 25 seconds after each clearance are mapped onto 12 states. Ten of them describe who has the ball and where, so either team in the box, either team in the defensive third (wide, half-space or central), or a corner or set piece against. The other two are where a sequence ends, either in a shot or in relief. From those transitions, the chance of a shot from each state is B = (I − Q)⁻¹A.

![Where play goes next, state by state](visuals/article/08_markov_matrix.png)

In the image above you can see the transitions. Most of the danger sits in one row. When the opponent has the ball in our box, 26% of transitions are a shot, while from anywhere in our own third more than half of them end in relief. Team chains are shrunk towards the league chain.

### 3.8 Ratings and player metrics

Each clearance is also treated as a contest between the clearer and the attacking team, rated weekly with Glicko-2. Player metrics are per 100 qualifying clearances and shrunk towards zero with an empirical-Bayes prior. The composite xClearance score combines relief above expected, second balls above expected and low shot risk, with first contacts and length at half weight. Players need 20 qualifying clearances to be ranked.

![Player scores are shrunk hard towards zero](visuals/article/09_shrinkage.png)

The image above shows how hard that shrinkage bites. Raw relief above expected spreads about ±8 points per 100 clearances across the 287 ranked players, and after shrinkage it's about ±0.4. I didn't choose to be that cautious. The strength of the shrinkage is estimated from the data, and the data says most of the raw spread is the "what happened next" part, which is noise.

## 4. Results

### 4.1 Model performance

First, can the models be trusted? All scores are out of fold, and the table below has the details. The execution model is the strongest, improving on a league-average baseline by 14.2% in Brier score, against 1.3% for the situation model.

![Out-of-fold model performance](visuals/article/10_model_performance.png)

All five models are well calibrated, with average errors under one percentage point. That matters more than AUC here, because every player metric is outcome minus forecast, and a biased forecast would hand everyone the same unearned credit. The second-ball model is the second strongest (AUC 0.685), driven by out of play, distance and landing spot. It's also the one place where attack-shape features helped, because who wins a loose ball depends on who is nearby. The results hold across competitions too, and relief rates differ by less than two points between leagues, so as far as this data can tell, clearing works the same way in the second tier.

### 4.2 Situation versus execution

The first research question has a clear answer. The situation explains 1.3% of the variance in relief, and adding the landing spot raises that to 14.2%, about ten times as much. Before the strike, the middle 80% of forecasts sit between 70% and 83%, and after it they span 62% to 92%. The cross, the pressure, the score and the minute move the forecast by a handful of points, while where the ball lands moves it by thirty.

Even the starting zone, the most visible part of the situation, moves relief by ten points at most, as you can see in the image below.

![Relief by starting zone](visuals/article/11_starting_zones_pitch.png)

The closer to the goal line, the harder the clearance, as you'd expect. But within the central zone alone, clearances under 15 metres bring relief 61% of the time and those of 25 to 30 metres 79%, so length matters more than where the clearance starts.

Execution is centred. The built-in check from 3.1 passes. The correlation between the situation forecast and execution is 0.002, and execution averages zero in every zone. Before distillation it failed, and clearances from the D got 2.3 points of credit just for where they started.

What didn't help. I spent more time on the situation model than on anything else. Eleven extra features from the raw events (possession length, attackers committed, our defenders in the box, rebounds, aerial duels, red cards) added 0.0004 AUC, and more tuning or adding set-piece clearances didn't help either. I think that negative result is worth saying out loud. In event data, the moment before a clearance says very little about whether it'll work. Either the execution decides it, or things event data can't see do, like where the nearest opponents are standing.

### 4.3 Anatomy of a good clearance

So what does a good clearance look like? Length is the clearest answer. In the image below you can see relief rise from 66% under 15 metres to 94% at 40 to 50 metres, while the opponent's shot rate within 25 seconds falls from 26% to 6%.

![Relief and shot rate by clearance length](visuals/article/12_length_relief_shot.png)

Part of the relief curve is definitional, because a ball that lands beyond our third can hardly fail within ten seconds. The shot curve is different, because shots count wherever the ball went, and they fall just as steeply. So long clearances really do lead to fewer shots.

The image below puts that on the pitch. For every starting zone, the arrow runs from the average contact point to the average landing spot. From every zone, the clearances that bring relief go further than the ones that fail, usually by four to six metres.

![Average clearance vectors](visuals/article/12a_average_vectors.png)

The next image shows what that does to execution value. A landing just outside our box, centrally, costs about 12 points of relief compared with the situation forecast. A landing past our own third adds 10 to 17, and the wide channels beat the middle in almost every row.

![Execution value by landing spot](visuals/article/12b_bin_value_relief.png)

The other execution features matter less, but each carries a clear signal, as the table below shows.

![Relief and shot rate by execution feature](visuals/article/13_execution_features.png)

The half-spaces are the sweet spot. Central clearances carry the highest shot risk (23.5%) because they land where the opponent's midfield is. Wide ones carry the lowest (9.3%) but often go out for a throw-in deep in our half. The half-spaces have the best relief rate (80.3%) with a middling shot risk.

Back the way it came beats switching. Sending the ball back to the side of the cross brings more relief (77.7% against 74.8%) and fewer shots (14.6% against 18.7%) than switching it. It's one of the top drivers in three of the models.

Out of play is a trade. Kicking it out drops relief to 58.5% and gives up the second ball, but it cuts the shot rate to 5.5%, a third of the in-play rate. In other words, the defender gives up territory to make the next 25 seconds safer.

Headers are harder to clear well. They bring less relief and more shots, and they're six metres shorter on average. Once the situation is accounted for, though, the difference disappears (−0.3 against −0.2 relief above expected), because headers tend to come from harder situations in the first place.

### 4.4 After the clearance

The Markov chain asks where play goes after the clearance, and how dangerous that is. One state dominates. If the opponent regains the ball in our box, play ends in a shot 32% of the time, compared with 5% to 6% when we have it anywhere in our own third.

![Shot probability by the state play moves into](visuals/article/14_markov_shot_by_state.png)

Two more things stand out in the image above. Possession matters more than location, as the opponent with the ball on the wing of our third (9.9%) is about as dangerous as us holding it in our own box (11.1%). And centre is worse than half-space, which is worse than wide, the same order as the landing lanes. (The low figure for corners is an artefact, because many corners aren't even taken within 25 seconds.) The table below shows where play goes first.

![Where play goes first](visuals/article/15_first_state.png)

A fifth of clearances bring relief straight away. The rest split almost evenly between us keeping the ball in our third (27%) and the opponent winning it back there (29%), and the second is more than twice as dangerous. The worst case is rare, 4.3%, but a third of those end in a shot.

This also exposes the weakness of the ten-second definition. A shot follows 48.6% of failed clearances, but that average hides a big spread, from 42% after box re-entries to 9.6% after throw-ins and 4.0% after corners. Ten seconds treats them all as equal failures, which is why I report the 25-second shot view next to relief.

The image below brings that 25-second view back to the landing spot. A clearance that drops centrally just outside our box is followed by a shot almost a third of the time (32.5%). Once the ball lands beyond our own third, that falls to between 4% and 13%, wherever it lands.

![Shot risk by landing spot](visuals/article/15a_bin_shot_risk.png)

### 4.5 Is it a skill?

The second question has a less comfortable answer. To test it, I split each player's matches into two alternating halves and correlate every metric between them, for the 265 players with at least ten qualifying clearances in each half. The image below shows the results, corrected to full-sample reliability.

![Full-sample reliability of player clearance metrics](visuals/article/16_reliability.png)

Relief above expected has a split-half correlation of 0.07. A player who looks good in odd-numbered matches is barely more likely to look good in even-numbered ones. Execution does slightly better (0.11), second balls show nothing (0.01), and only average length has a real signal (0.31 for the full sample). Teams show the same pattern: relief above expected doesn't repeat (−0.03), but clearance length does (0.36), which suggests length is coached rather than individual.

How much data would it take? For relief above expected to reach a reliability of 0.7, a player would need about 450 qualifying clearances. The median ranked player has 29, the most prolific 94. This is the "what happened next" part from 3.1 at work: with 30 clearances, binomial noise alone is about 7.7 percentage points, while the real differences between defenders are a few points.

So clearing well may well be a skill, but over a few dozen attempts it gets swamped by noise. Where a defender sends the ball is repeatable, but whether it works on the day depends on who's standing where it lands.

### 4.6 Players and teams

With that in mind, I'd read the leaderboard below as a description of what happened rather than a forecast. It ranks players with at least 20 qualifying clearances by the composite score, which already shrinks each component by sample size.

![Top ten by xClearance score](visuals/article/17_leaderboard.png)

Seven of the top ten clear further than the median ranked player (23.7 metres), which makes sense, as length is the part with most signal. Van der Hoorn and Lambrix stand out on execution, and Mechele on relief above expected despite the shortest clearances of the ten. But Blondeel (20 clearances) and Gillekens (23) sit near the minimum, with relief rates that carry eight to nine points of noise, while Lambrix (94) and Mechele (73) deserve the most weight. I'd use this list to decide who to watch, and the video to decide what it means.

At team level, style is stable even if outcomes aren't. The longest clearers are all Eredivisie sides (PEC Zwolle 25.8 metres, PSV 25.3, Go Ahead Eagles 25.2), the shortest all Challenger Pro League sides (Club NXT 21.6, Beveren 21.7, RWDM 21.8). Yet team length barely correlates with team relief (−0.04). Teams that clear long may simply be under more pressure, which the clearance-level models control for and raw averages don't.

## 5. Discussion

The two questions got very different answers, and that difference is the most useful thing here. At the level of the clearance, where the ball lands matters a lot, in every league. At the level of the player, the same metrics barely repeat. Those two findings fit together fine. A coach can be sure that a 30-metre clearance into the half-space beats a 12-metre header into the D, and still not tell from 30 clearances which of two centre-backs does the first more often. The difference comes down to luck, whether the ball lands near a free opponent or not.

For coaches, the findings turn into principles most of them already teach, now with a price on each: distance first, aim for the half-spaces, send it back the way it came, and use the touchline when you need safety more than territory.

For recruitment, the honest use is narrow. xClearance describes a defender's clearing style reliably, especially length, and flags unusual outcomes. It can't yet separate a good clearer from a lucky one. Use it to choose who and what to watch, and make the call on video. That goes against a habit in our field, mine included, of publishing a leaderboard the moment a model exists.

For how we talk about defending, "cleared" covers a lot of different outcomes. A quarter of clearances fail within ten seconds, so I'd rather describe a clearance as a bet on where the next contest happens. The defender sets the odds with where they send the ball, and the rest is largely out of their hands.

On method, two choices should carry over to other models. Sharing match-grouped folds across the whole pipeline removed a small optimism from every score, and checking that an "after minus before" value averages zero caught a bias that only distillation fixed.

## 6. Limitations

Event data sees the ball, but not the players. This is the biggest limitation. Nobody's position at the landing spot is known, and the proxies I tried didn't help. Tracking data would show whether the situation really doesn't matter, or whether event data just can't see it.

The windows are my choices. Ten, twelve and twenty-five seconds are reasonable but arbitrary, and the ten-second window treats a throw-in like a shot. A continuous outcome, like the change in the chance of conceding, is the natural next version.

The qualifying filter depends on execution. I only judge clearances that leave the danger area. That keeps players comparable, but it hides the third that don't, which bring relief only 35% of the time. A full model would treat qualifying as a first stage.

Samples and scope. The median ranked player has 29 clearances. The data is open play only, four leagues in two similar footballing countries, and one provider's definition of a clearance. Set pieces need their own model, and other leagues or providers would need the model rebuilt rather than just re-run.

## 7. Conclusion

Back to that rugby match. A kick to touch is a bet on where the next contest happens, and so is a box clearance. Across 18,054 open-play clearances in Dutch and Belgian football, the price of that bet is set almost entirely after the ball is struck. The situation moves the odds by a few points, and the landing spot moves them by thirty. So go long, aim for the half-spaces, send it back the way it came, and use the touchline when you need to.

Who does that best is much harder to say. With a reliability of 0.07, relief above expected can't rank defenders yet. The value of xClearance is in describing what a good clearance is, and the next step is adding the players that event data leaves out.

*Data: Opta. All modelled values in this article are Waltzing Analytics computations.*

## Sources

Brown, W. (1910). Some experimental results in the correlation of mental abilities. British Journal of Psychology, 3(3), 296–322.

Decroos, T., Bransen, L., Van Haaren, J. and Davis, J. (2019). Actions speak louder than goals: Valuing player actions in soccer. Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 1851–1861.

Efron, B. and Morris, C. (1975). Data analysis using Stein's estimator and its generalizations. Journal of the American Statistical Association, 70(350), 311–319.

Fernández, J., Bornn, L. and Cervone, D. (2019). Decomposing the immeasurable sport: A deep learning expected possession value framework for soccer. MIT Sloan Sports Analytics Conference.

Glickman, M. E. (2012). Example of the Glicko-2 system. Boston University.

Hinton, G., Vinyals, O. and Dean, J. (2015). Distilling the knowledge in a neural network. arXiv:1503.02531.

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q. and Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. Advances in Neural Information Processing Systems 30.

Rudd, S. (2011). A framework for tactical analysis and individual offensive production assessment in soccer using Markov chains. New England Symposium on Statistics in Sports.

Singh, K. (2018). Introducing Expected Threat (xT). Blog post, karun.in.

Spearman, C. (1910). Correlation calculated from faulty data. British Journal of Psychology, 3(3), 271–295.
