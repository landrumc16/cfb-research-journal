# Preregistration: C-20261224T1608Z-Q-033 (committed and pushed before any special-teams gap or residual is computed)

Question: how large is the per-game special-teams contribution (FG points over expectation + net return-TD points) of
power-conference teams compared with Group of Five teams, 2016-2024 regular season, and could it account for a
meaningful part of the ~4-point power-side residual against the v8 replay's pregame gaps (C-20261224T0412Z-Q-029-S1)?

Inputs (overlay checked against production main this cycle): data/knowledge/acquired/special_teams_plays-2016..2024
(regular-season only, D4) and research/v8/team-games, built exactly as C-20261224T1225Z-Q-032's season() (reused);
research/v8/challenger-features.json.gz gaps and power flags, calibrated as in Q-029-S1 (home margin = a + b x gap, OLS
on all 2017-2024 gap records matched to regular-season FBS games). 2025 never opened; postseason excluded.

Group of Five (primary): the non-power side's team_conf is American Athletic, Conference USA, Mid-American, Mountain
West or Sun Belt (FBS independents and others excluded, per the review of Q-029-S1).
ST(team, season) = fg_poe + ret_td per game (Q-032 definitions).

Part 1 (descriptive): mean ST per game of power vs Group of Five team-seasons, 2016-2024, and the difference.
Part 2 (decides the verdict): over power-vs-Group-of-Five cross-conference games in weeks 4-14 of 2017-2024 with gaps,
A = mean of (power team's same-season ST - opponent's same-season ST). Same-season values include the game itself, so
A is an accounting estimate of how much margin special teams supplied on average, not a pregame predictor.
H: special teams account for a meaningful part (at least 1 point) of the residual. Supported if A's 95% CI lies
entirely above 1.0; contradicted if entirely below 1.0; inconclusive otherwise. Season-block bootstrap (whole seasons
resampled), 2,000 reps, seed 20261224.
Secondary (descriptive): the power-side residual M before and after regressing residuals on the ST difference (the
intercept at zero ST difference); the same with the previous season's ST (pregame-knowable); all non-power opponents.
