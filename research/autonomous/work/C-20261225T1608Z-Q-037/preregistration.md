# Preregistration: C-20261225T1608Z-Q-037 (committed and pushed before any period-specific residual is computed)

Question: did the power-side residual against non-power opponents (v8 replay gaps, weeks 4-14, regular season)
change between 2017-2020 and 2022-2024? 2021 is a boundary season, reported separately. The policy timing named in
the queue item (NIL and the one-time transfer rule in 2021) is context only; this cycle verifies no policy facts and
files none.

Data: rows, calibration and selection of C-20261224T1608Z-Q-033/st_gap.py (reused): home margin = a + b x gap, OLS on
all matched 2017-2024 records; power vs non-power cross-conference games (home_power != away_power), weeks 4-14;
residual from the power side. No recruiting join (so no team-name alias issue). 2025 never opened; postseason excluded.

Quantity: D = M(2022-2024) - M(2017-2020), M = mean power-side residual.
Uncertainty: bootstrap resampling games within each period, 2,000 reps, seed 20261225 (season-block resampling is
too coarse with 3-4 seasons per period; reported as a secondary).
Verdict (H: the residual changed): supported if D's 95% CI excludes 0 (direction reported); contradicted if the CI
lies entirely within -2 to +2 points (no change of practical size); inconclusive otherwise.
Secondary (descriptive): M for 2021 alone; Group of Five conference opponents only; calibration refitted separately
within each period; season-block bootstrap; M by season.
