# Preregistration: C-20270102T1608Z-Q-070 (desk A, 2027-01-02; committed and pushed before any decomposition is computed)

**Question.** Was the weak 2026 weeks 5-14 no-prior replay forecasting mainly miscalibration or poorer ordering of
teams? FBS-vs-FBS regular season, 2016-2024 and 2026. 2025 is never loaded. League level only; no team names written.

**Forecasts.** The C-20261228T0412Z-Q-044 no-prior replay as re-implemented in C-20270101T2007Z-Q-066/links.py (games(),
ridge(), Phi from C-20261223T1608Z-Q-025-S1/replay.py; penalty 3.0; home edge fitted, 2.5 fixed with no past games;
p = Phi(m/16); ties dropped), weeks 5-14.

**Murphy decomposition.** Ten equal-width probability bins [0, 0.1), ..., [0.9, 1.0]. Brier = REL - RES + UNC (+ a small
within-bin term W, reported). REL = reliability (miscalibration; lower is better), RES = resolution (ordering; higher is
better), UNC = base-rate uncertainty.

**Primary.** Excess of 2026 over the mean of the eight full reference seasons 2016-2019 and
2021-2024 (2020 reported, excluded): dB = B_2026 - mean B_ref, dREL = REL_2026 - mean REL_ref,
dRES = mean RES_ref - RES_2026 (positive = worse ordering), dUNC and dW likewise.

**Rule** (H: the 2026 weakness was mainly miscalibration).
- Supported if dREL > 0.5 x dB AND REL_2026 exceeds the maximum REL of the eight reference seasons.
- Contradicted if dREL <= 0.25 x dB.
- Inconclusive otherwise.

**Secondary.** Per-season in-sample refit of the probability scale sigma in Phi(m/sigma) (grid 8 to 40 by 0.25);
Brier at the refitted scale and 2026 rank; fitted sigma per season. A 2026 that stays worst after refitting points to
ordering, not the scale.

**Limits.** No web, no CFBD, no reserved samples.
