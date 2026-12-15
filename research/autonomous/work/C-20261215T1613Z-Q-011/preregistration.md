# Q-011 preregistration (committed and pushed before any result is computed)

Question: do season-to-date unit edges (rushing offense success rate against the opponent's rushing success allowed;
passing/dropback offense against dropback success allowed) explain final margin beyond a pregame strength baseline?

## Data (retained only; no web, no CFBD)

research/v8/team-games, REGULAR SEASON, FBS vs FBS, rows with plays. Seasons 2016-2024 and 2026. 2025 is never loaded
(R-2025-W6-14 lies inside it; the whole season is skipped). Postseason excluded (R-POST). One row per game, from the
perspective of the home team (neutral site: alphabetically first team). Season-to-date profiles use only that season's
FBS-vs-FBS regular-season games dated before kickoff; both teams need >= 3 prior games.

Season-to-date quantities per team: ppg, papg; rushing success rate (rush_succ/rush) and dropback success rate
(db_succ/db) on offense; the same rates allowed on defense; overall success rate (succ/plays) on offense and allowed.

## Predictors (A = perspective team, B = opponent)

- d (points baseline, as in research/v10/context/matchup-dynamics): ((A ppg + B papg) - (B ppg + A papg)) / 2; home
  indicator (1 if A at home, 0 at neutral).
- RushEdge = (A rush SR off + B rush SR allowed) - (B rush SR off + A rush SR allowed).
- PassEdge = the same with dropback SR.
- SREdge = the same with overall success rate (unit-blind efficiency baseline).

## Models (OLS on margin = A points - B points)

- M0: d + home
- M1: d + home + RushEdge + PassEdge
- M2: d + home + SREdge
- M3: d + home + SREdge + RushEdge + PassEdge   (do unit splits add beyond unit-blind efficiency?)

Fitted on development seasons 2016-2021; evaluated out of sample on validation seasons 2022, 2023, 2024, 2026 pooled.
Improvement = RMSE(simpler) - RMSE(richer) on validation; 95% CI from 2000 bootstrap resamples of validation games,
seed 20261215 (coefficients held fixed).

## Tests and decision rule

- T1 (beyond points baseline): M1 vs M0. Passes if improvement >= 0.15 points and its CI lower bound > 0.
- T2 (unit-specific beyond efficiency): M3 vs M2. Passes if its CI lower bound > 0.

Verdict for H ("unit edges explain final margin beyond a pregame strength baseline"):
- supported     : T1 passes and T2 passes
- mixed         : T1 passes, T2 fails (edges help only as a better strength measure, not as unit-specific matchups)
- contradicted  : T1 CI upper bound < 0.15
- inconclusive  : anything else

Descriptive (no verdict weight): development coefficients; per-validation-season improvements; T2 with M1 vs M2.
Any "supported" result is predictive association, not a causal statement about units.
