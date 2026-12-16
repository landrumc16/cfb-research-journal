# C-20261216T0408Z-Q-013 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question (Q-013): do pass-heavy offenses lose more of their usual efficiency against high-sack-rate defenses than
run-heavy offenses do, after opponent strength?

Deviation stated in advance: the retained team-game rows have no down split, so early-down dropback share cannot be
measured. Overall dropback share (db / (rush + db)) stands in for it; it is partly a product of game state. Early-down
share is recorded as unknown [U].

Data. research/v8/team-games, regular season, FBS vs FBS, has_plays, each side >= 30 rush + dropback. Seasons 2016-2024
and 2026. 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). Sample-ledger disclosure: these seasons were
used for the 2016-2026 matchup-dynamics style-clash tests S1-S3 (pace, run-heavy into run defense, boom-or-bust into
explosive-limiting defense). None tested pass-heavy offenses against sack-rate defenses, so this is a new question on
seen games, not an independent confirmation of S1-S3.

Pregame profiles (season-to-date, games on earlier dates only; both teams >= 3 prior eligible games):
 offense: success rate (succ / plays), dropback share; defense: success rate allowed, sack rate (sacks forced /
 opponent dropbacks); league success rate = mean of all eligible team-games earlier in the season.
Outcome for each offense-game: success-rate residual = game success rate - (offense SR + defense SR allowed - league SR).
Groups, cut within each season over the offense-game rows: pass-heavy = top tercile of offense dropback share,
run-heavy = bottom tercile; high-sack defense = top tercile of defense sack rate, other = the rest.

Primary statistic: DiD = [mean resid(pass-heavy vs high-sack) - mean resid(pass-heavy vs other)]
                       - [mean resid(run-heavy vs high-sack) - mean resid(run-heavy vs other)]; predicted < 0.
Uncertainty: 2,000 bootstrap resamples of games (both offense rows of a game move together), seed 20261216.
Practical threshold: 0.015 success rate (1.5 percentage points).
Decision rule:
 - supported    : CI upper bound < 0 and DiD <= -0.015
 - mixed        : CI upper bound < 0 and DiD > -0.015 (real but below the practical threshold)
 - contradicted : CI lower bound > -0.015 (a practically meaningful extra loss is ruled out)
 - inconclusive : otherwise
Descriptive (no verdict weight): the same DiD on dropback success rate (db_succ / db, residualised the same way) and on
sacks per dropback; the DiD in 2016-2020 and in 2021-2024 + 2026 separately; a continuous OLS of the residual on
standardised dropback share, sack rate and their product. Association only; no causal or schematic claim.
