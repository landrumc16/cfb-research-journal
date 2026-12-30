# Preregistration: C-20261230T1608Z-Q-055-S1 (committed and pushed before any model is evaluated)

Question: out of sample (fit on 2016-2020, test on 2021-2024 regular season, weeks 5-14), does shrinking the no-prior
replay's in-season home edge reduce margin error?

Leakage note: the full-season home edge is not known during a season, so it cannot be used directly. The shrinkage
target is fixed from training seasons only: H0 = mean of full-season home edges (ridge penalty 3.0, all weeks) over
2016-2020.

Replay: C-20261228T0412Z-Q-044/predictability.py run(s, False) (reused), patched only to keep the in-season home edge
h, the rating difference d = m - h x home, the site flag and the margin. 2025 never loaded; postseason excluded.
Shrunk prediction: m(lambda) = (lambda x h + (1 - lambda) x H0) x home + d, lambda in {0, 0.25, 0.5, 0.75, 1}
(lambda = 1 is the original replay). lambda is chosen by minimum MAE on 2016-2020 weeks 5-14.
Quantity: dMAE = MAE(m(lambda*)) - MAE(m(1)) on 2021-2024 weeks 5-14 games.
Uncertainty: joint bootstrap resampling (season, week) blocks of training and test games, re-choosing lambda each rep
(H0 held fixed), 2,000 reps, seed 20261230.
Verdict (H: shrinking the home edge helps): supported if dMAE's CI is entirely below 0; contradicted if entirely above
0; inconclusive otherwise.
Secondary (descriptive): chosen lambda; H0; dMAE for each lambda on the test seasons; the same for 2026 (descriptive
only, since 2026 has no prior and is a separate reference).
