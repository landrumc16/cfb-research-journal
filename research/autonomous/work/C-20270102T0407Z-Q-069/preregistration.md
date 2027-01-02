# Preregistration: C-20270102T0407Z-Q-069 (desk B, 2027-01-02; committed and pushed before any capped fit is run)

**Question.** Would capping game margins in the early-season ridge fit improve the no-prior replay forecasts for weeks
5-8 more in 2026 than in 2016-2024? FBS-vs-FBS regular season. 2025 is never loaded. League level only; no team names.

**Known before this cycle.** C-20261228T0412Z-Q-044: 2026 had the worst no-prior replay Brier for weeks 5-14.
C-20270101T2007Z-Q-066: weeks 5-8 Brier 0.226 in 2026, the worst of ten seasons. C-20270101T1608Z-Q-065 (reviewed,
qualified): weeks 1-4 ratings the least informative about weeks 10-14 in 2026, ordinary against weeks 5-14.
Margin caps have not been tested in any cycle.

**Method.** games(), ridge() and Phi from C-20261223T1608Z-Q-025-S1/replay.py (code, not output). For each week w in 5-8,
fit ridge on games before w (penalty 3.0, no prior, home edge fitted; 2.5 fixed if no past games, as in Q-044), with
each fitted margin clipped to [-C, C]. Forecast P(home win) = Phi(m/16), as in Q-044; ties dropped. C = none (baseline),
28, 21. Outcomes are always actual results.

**Measures.** Brier per season for each C; D_C = Brier(baseline) - Brier(cap C), positive = capping helps.
Secondary (scale-free): share of non-tied games won by the forecast favourite.

**Rule.** H: capping helps 2026 more than other seasons. Primary: D_21.
- Supported if D_21 in 2026 exceeds the 2016-2024 maximum AND the 2026 paired game-bootstrap CI for D_21 (2,000 reps,
  seed 20270102) has lower bound above 0.
- Contradicted if D_21 in 2026 is at or below the 2016-2024 median.
- Inconclusive otherwise.
- Descriptive: D_28; favourite-win shares; 2026 rank.

**Caveat stated in advance.** The Phi scale of 16 was set for uncapped ratings; capped ratings have a narrower spread,
so Brier can move for calibration reasons. The favourite-win share is reported to separate ordering from calibration.

**Limits.** No web, no CFBD, no reserved samples.
