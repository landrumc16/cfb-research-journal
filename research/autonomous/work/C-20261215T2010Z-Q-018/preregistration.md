# C-20261215T2010Z-Q-018 preregistration (first committed as work/C-20261215T2025Z-Q-018 in 5008ca9e, before any result was computed; renamed to match the cycle start time, text unchanged)

Question (Q-018): for completed 2026 regular-season games with authentic archived pregame forecasts, which unit-level
gaps (rushing success, passing success, turnovers, red-zone touchdown rate, field position) best account for the
largest forecast misses?

Sample. data/pregame-2026-history.json (production overlay, read-only) entries with source == "generated_before_kickoff"
and forecast_recorded_at earlier than scheduled_kickoff_at ("authentic"), joined by game_id to both team rows of
research/v8/team-games/2026.json.gz: regular season, both teams FBS, has_plays, each side >= 30 rush+dropback.
Postseason excluded (R-POST); 2025 never loaded (R-2025-W6-14). Forecasts are evaluated, never refitted or tuned.

Miss. miss = actual home margin (pf - pa, forecast's home team) - forecast home_margin.

Observed unit gaps (home minus away, after the game):
 rush = rush success rate gap (rush_succ / rush); pass = dropback success rate gap (db_succ / db);
 to = turnover margin (away turnovers - home turnovers); rz = red-zone TD rate gap (rz_td / rz_trips; a side with
 no trips takes the sample mean rate). Field position: no start-yardline field exists in the retained team-game rows,
 so it cannot be measured here and is recorded as unknown [U].
Surprise. Each gap is residualised on the forecast home_margin (OLS within the sample) and standardised, so it measures
the part of the unit gap the forecast did not anticipate.

Primary analysis. OLS of miss on the four standardised surprises. Each unit's unique contribution = drop in R^2 when
that unit is removed from the full model. Game-resampling bootstrap, 2000 reps, seed 20261215; record how often each
unit ranks first.
Decision rule:
 - supported    : one unit ranks first in >= 90% of replicates (that unit "best accounts" for misses);
 - mixed        : no unit reaches 90%, but the top two together rank first in >= 90%;
 - inconclusive : otherwise.
Largest misses (descriptive, secondary): the top 10% of games by |miss|; for each, the unit with the largest
|coefficient x surprise| in the direction of the miss; counts by unit, compared with the same counts in all games.
Also descriptive: full-model R^2, mean |miss|, and the share of games where the forecast picked the wrong winner.
No causal claim: observed gaps are partly consequences of game script.
