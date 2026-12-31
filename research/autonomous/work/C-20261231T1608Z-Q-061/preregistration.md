# Preregistration: C-20261231T1608Z-Q-061 (committed and pushed before any model is evaluated)

Question: out of sample (train 2019-2021, test 2022-2024 regular season, weeks 8-14), does a combined adjustment
(fixed home edge from earlier seasons plus the blue-chip gap) on weekly-updated ridge ratings reduce margin error more
than either adjustment alone?

Rows: as in C-20261230T0412Z-Q-054/compare.py (reused, patched only to keep the weekly home edge hw, the weekly
rating difference dk and the site flag): weeks 8-14 FBS-vs-FBS games, weekly ridge ratings on all earlier games
(penalty 1.0), alias-corrected four-class blue-chip gap T. For season s, H0(s) = mean full-season home edge (same
ridge, penalty 1.0, all regular-season FBS-vs-FBS games) over retained seasons 2016..s-1. 2025 never loaded.
Predictors: k = hw x home + dk (weekly); kH = H0(s) x home + dk (fixed home edge).
Models (OLS, fit 2019-2021): A: y ~ k; H: y ~ kH; T: y ~ k + T; HT: y ~ kH + T. Test MAE on 2022-2024.
Quantity: Delta = MAE(HT) - min(MAE(H), MAE(T)) on the test games, with the minimum taken on the point estimates
and the same adjustment kept in every bootstrap rep.
Uncertainty: joint (season, week) block bootstrap of training and test games with refitting, 2,000 reps, seed
20261231.
Verdict (H: the combination beats either alone): supported if Delta's 95% CI is entirely below 0; contradicted if
entirely above 0; inconclusive otherwise.
Secondary (descriptive): each model's test MAE and gain against A; the fitted talent coefficient in T and HT.
