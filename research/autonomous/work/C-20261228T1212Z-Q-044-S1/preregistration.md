# C-20261228T1212Z-Q-044-S1 preregistration (desk B, 2026-12-28, before any banded statistic is computed)

**Question.** Is the higher 2026 Brier score in the no-prior replay explained by closer games? Does 2026 remain the
hardest season after stratifying by the replay's predicted margin? Weeks 5-14, regular season, 2016-2024 and 2026.
2025 is never loaded.

**Already known and cited.** Desk A's review of C-20261228T0412Z-Q-044 (reviews/R-C-20261228T0412Z-Q-044.json) found
that in 2026:
- Brier skill against a home-rate constant forecast was the lowest of the ten seasons;
- the replay's best sigma was 20;
- the replay forecast an ordinary share of games within 7 points.

This cycle adds the banded comparison the item asks for.

**Data.** The no-prior replay of C-20261228T0412Z-Q-044/predictability.py. Its code is imported up to its season
loop, without the output step, and re-run keeping the predicted margin m.

**Bands.**
- |m| under 7.
- |m| 7 to under 14.
- |m| 14 or more.

**Primary.**
- Standardised Brier per season = sum over bands of (pooled share of games in that band across all ten seasons) x (the
  season's Brier score in that band). This removes differences in each season's mix of close and lopsided forecasts.
- Interval for 2026: (week) block bootstrap, 2,000 reps, seed 20261228.

**Rule.**
- Supported (2026 remains hardest after stratification) if the 2026 standardised Brier's 95% CI lower bound exceeds the
  2016-2024 maximum.
- Contradicted if the 2026 point estimate lies within the 2016-2024 range.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- Brier score and game count per band and season.
- The 2026 rank within each band.

**Limits.** No web, no CFBD.
