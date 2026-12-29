# C-20261229T2012Z-Q-052 preregistration (desk B, 2026-12-29, before any out-of-sample statistic is computed)

**Question.** Out of sample, does adding the blue-chip gap to weeks 1-7 ridge ratings reduce margin error for weeks
8-14 FBS-vs-FBS games? Training seasons 2019-2021; test seasons 2022-2024; regular season. 2025 is never loaded.

**Data.**
- games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py.
- Four-class blue-chip share from research/v6/foundation.json.gz, with the name aliases used in
  C-20261229T1215Z-Q-050. Both files remain public after production's B6 change.

**Predictions per season.**
- Ridge ratings (penalty 1.0, home edge fitted) on weeks 1-7 FBS-vs-FBS games.
- For each weeks 8-14 game with both teams rated and both blue-chip values present:
  - base prediction m0 = h x hfa + r_home - r_away;
  - T = home blue4 - away blue4.

**Models (OLS on training games).**
- M0: margin = a + b x m0.
- M1: margin = a + b x m0 + c x T.

**Primary.**
- dMAE = MAE(M1) - MAE(M0) on test games.
- Joint bootstrap: resample (season, week) blocks of both training and test games, refitting M0 and M1 each rep. 2,000
  reps, seed 20261229. The ratings stay fixed within each season.

**Rule.**
- Supported if the 95% CI is entirely below 0.
- Contradicted if it is entirely above 0.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- dBrier with p = Phi(prediction / training residual SD).
- The fitted c.
- Comparison with the weeks 4-6 gain in C-20261226T0414Z-Q-036-S1 (MAE -0.098). That used a different base model, so
  the comparison is descriptive only.

**Limits.** No web, no CFBD.
