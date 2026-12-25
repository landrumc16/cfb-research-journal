# Preregistration: C-20261225T0808Z-Q-034-S1 (committed and pushed before any residual-talent association is computed)

Question: is the power-side residual against non-power opponents (v8 replay gaps, weeks 4-14, 2017-2024 regular
season) related to the talent gap between the teams, i.e. does the replay's season-to-date gap under-weight roster
talent?

Data: the matched gap records and calibration of C-20261224T1608Z-Q-033/st_gap.py (reused: home margin = a + b x gap,
OLS on all matched 2017-2024 records; residual e = margin - fit). Talent: four-class blue-chip share (classes s-3..s,
class-size weighted) from research/v6/foundation.json.gz, available for seasons 2019-2024, so the talent analysis
uses 2019-2024 records (calibration still fitted on all 2017-2024 records, as in the origin). Talent gap T = home
blue4 - away blue4, in percentage points. 2025 never opened; postseason excluded.

Primary: over all matched 2019-2024 games in weeks 4-14 with both teams' blue4, OLS of e on T (with intercept).
Quantity: the coefficient on T per 10 percentage points. Season-block bootstrap (whole seasons resampled, calibration
refitted), 2,000 reps, seed 20261225.
Verdict (H: the gap under-weights talent): supported if the CI lies entirely above 0; contradicted if entirely below 0;
inconclusive otherwise.
Secondary (descriptive): the same coefficient within same-conference games only; the power-side residual in
power-vs-non-power games before and after subtracting the fitted talent term; the mean talent gap in those games.
