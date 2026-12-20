# C-20261220T2008Z-Q-011-S1 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question: do season-to-date rushing and dropback success edges add beyond a unit-blind overall success-rate edge in
games the points baseline rates close (|d| < 3), where matchup detail could decide a toss-up?

Seen before: C-20261215T1613Z-Q-011 (upheld) reported T2 (M3 vs M2) over all 2,140 validation games, +0.015 RMSE points
(CI -0.019 to +0.048). Its review (this desk, 2026-12-16) reported, exploratorily, the 428 validation games with the
largest rushing/dropback edge disagreement (+0.114, CI -0.024 to +0.247). Neither looked at games with |d| < 3; the
toss-up subset's results have not been computed.

Data and models: exactly C-20261215T1613Z-Q-011's unit_edges.py (season() builder, MODELS, development seasons
2016-2021, validation 2022-2024 and 2026). Coefficients fitted on ALL development games, as in Q-011, never refitted on
validation. 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST).
Subset: validation games with |d| < 3 points (d = Q-011's points baseline, before the home term).

Primary statistic: RMSE(M2) - RMSE(M3) in the toss-up subset (does the unit split add beyond overall success rate?).
2,000 bootstrap resamples of subset games, seed 20261220.
Decision rule (H: "unit edges add beyond overall efficiency in toss-up games"):
 - supported    : CI lower bound > 0 and improvement >= 0.15 points
 - mixed        : CI lower bound > 0 and improvement < 0.15
 - contradicted : CI upper bound < 0.15 (a practically meaningful gain is ruled out)
 - inconclusive : otherwise
Descriptive: subset size; RMSE of M0-M3 in the subset; winner-pick accuracy (sign of predicted margin vs result, ties
excluded) for M2 and M3 with the difference's CI; the same statistic with coefficients refitted on development
toss-ups only. Association only.
