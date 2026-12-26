# Preregistration: C-20261226T0808Z-Q-039 (committed and pushed before any model is fitted)

Question: does the difference in returning production (retained percentPPA, extreme values clipped) add
out-of-sample value to the v8 replay gap in weeks 4-6 of 2022-2024 regular seasons, trained on 2019-2021?

Data: rows of C-20261225T2014Z-Q-036/oos.py (reused; replay gap matched to regular-season FBS games, alias-corrected
talent gap T). Returning production: data/knowledge/acquired/returning-YYYY.json percentPPA, clipped to [0, 1]
(values run from -3.1 to 1.7); R = 100 x (home - away). Games where either team lacks percentPPA are dropped and
counted. 2025 never opened; postseason excluded.

Models (OLS): M0 margin ~ gap; M1 margin ~ gap + R. Train: 2019-2021, weeks 4-6. Test: 2022-2024, weeks 4-6.
Quantity: dMAE = MAE(M1) - MAE(M0) on test games.
Uncertainty (primary): joint bootstrap resampling (season, week) blocks of both training and test games and refitting
each rep, 2,000 reps, seed 20261226 (the review of C-20261226T0414Z-Q-036-S1 showed a fixed-fit interval is too narrow).
Verdict (H: returning production adds value): supported if the CI is entirely below 0; contradicted if entirely above
0; inconclusive otherwise.
Secondary (descriptive): the fixed-fit interval; training on weeks 4-14 instead; M2 = gap + T + R against gap + T;
the fitted R coefficient; Brier with p = Phi(prediction / training residual SD).
