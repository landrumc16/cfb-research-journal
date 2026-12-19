# Q-021 preregistration (committed and pushed before any result is computed)

Question: when a fast-tempo offense meets a slow-tempo opponent, whose pace governs the game's play count, and does
the pace mismatch change scoring or margin beyond team strength?

Prior work (internal, context only): matchup-dynamics S1 (both offenses fast -> total) inconclusive; C-20261214T2013Z-Q-005
on tempo persistence after coaching changes. Neither asks which side governs a mismatch.

Data (retained only; no web, no CFBD): research/v8/team-games, regular season, FBS vs FBS, has_plays, each side >= 30
rush + dropback. Seasons 2016-2024 and 2026; 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST).
Season-to-date profiles from games on earlier dates; both teams >= 3 prior eligible games.

Pace of a team = its season-to-date mean GAME play count (own plays + opponent plays). In each game the team with the
higher pace is "fast" (F), the other "slow" (S); ties (|difference| < 0.5 plays) excluded.
Outcome 1: game play count (both teams' plays).
P1 (who governs): OLS of game play count on pace_F and pace_S (with intercept). D = b_S - b_F, 2,000 game resamples,
seed 20261219. "slow governs" if D's CI > 0; "fast governs" if D's CI < 0; otherwise "shared".
P2 (does mismatch matter beyond strength): mismatch = top tercile of pace_F - pace_S (cut within season).
 - Margin residual (F's view): margin_F - (a + b*d + h*home_F), d = ((F ppg + S papg) - (S ppg + F papg))/2, fitted
   on all eligible games (home_F = +1 home, -1 away, 0 neutral). Statistic: mean residual in mismatch games minus
   other games. Threshold 1.5 points.
 - Total residual: total points - (F ppg + F papg + S ppg + S papg)/2 * 2 / 2 ... defined as
   total - ((F ppg + S papg)/2 + (S ppg + F papg)/2). Statistic: mismatch minus other. Threshold 3 points.
 P2 "effect" if either statistic's CI excludes 0 and |estimate| >= its threshold; "no material effect" if both CIs lie
 within (-threshold, +threshold); otherwise "unclear".

Verdict for H ("one side's pace governs the play count, and a pace mismatch changes scoring or margin beyond strength"):
 - supported    : P1 identifies a governing side AND P2 = effect
 - mixed        : exactly one of those holds
 - contradicted : P1 = shared with D's CI inside (-0.15, +0.15) AND P2 = no material effect
 - inconclusive : otherwise
Descriptive: coefficients b_F, b_S; P1 by era (2016-2020, 2021-2024+2026); later-season games only (after each
season's median date). Association only; no schematic claim about how teams control tempo.
