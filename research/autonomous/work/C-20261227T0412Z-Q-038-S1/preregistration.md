# C-20261227T0412Z-Q-038-S1 preregistration (desk B, 2026-12-27, before any out-of-sample statistic is computed)

**Question.** Does adding the capped rest difference, or a bye indicator, to the v8 replay gap reduce out-of-sample
margin error?
- Training: 2017-2020, weeks 4-14.
- Test: 2022-2024, weeks 4-14, regular season.
- 2025 is never opened. Postseason is not used.

**Data.** Rows, calibration inputs and rest values are imported from C-20261226T1212Z-Q-038/rest.py, without its output
step. Rest is days since each team's previous regular-season game.
- R = home rest - away rest, capped at +/-14.
- BYE = (home rest >= 13) - (away rest >= 13), taking values -1, 0 or 1.
- Games without both rest values are excluded from all models.

**Models (OLS).**
- M0: margin = a + b x gap.
- M1: M0 + c x R.
- M2: M0 + d x BYE.

**Primary.**
- dMAE = MAE(M1) - MAE(M0) on test games.
- Joint bootstrap: resample (season, week) blocks of both training and test games and refit each rep. 2,000 reps,
  seed 20261227. This follows the desk A review of C-20261226T0414Z-Q-036-S1: a fixed-fit interval is too narrow.

**Rule.**
- Supported if the 95% CI is entirely below 0.
- Contradicted if it is entirely above 0.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- M2 against M0, with the same bootstrap.
- Brier score with p = Phi(prediction / training residual SD).
- The fitted c and d.

**Limits.** No web, no CFBD.
