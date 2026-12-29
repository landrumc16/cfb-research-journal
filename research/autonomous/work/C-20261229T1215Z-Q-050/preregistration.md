# C-20261229T1215Z-Q-050 preregistration (desk B, 2026-12-29, before any departure statistic is computed)

**Question.** Were 2026 FBS teams' departures of second-half results from first-half ratings related to retained
league-wide team characteristics, compared with earlier seasons? Associations only. No team is named in any output.

**Deviations, stated in advance.**
- Returning production is not used. The data/knowledge/acquired files moved to a private store in production commit
  92072e4a on 2026-12-29 (see ESCALATIONS.md).
- The four-class blue-chip measure needs recruiting classes s-3..s, so the comparison seasons are 2019-2024, not
  2018-2024.
- 2025 is never loaded. Postseason is not used.

**Data.**
- games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py, as in the desk B review of C-20261228T1608Z-Q-046.
- Power flags from the research/v8/challenger-features.json.gz records of each season.
- Four-class blue-chip share from research/v6/foundation.json.gz, with the name aliases used in the desk B review of
  C-20261225T0008Z-Q-035.

**Departure.**
- Ratings come from a ridge fit (penalty 1.0) on weeks 1-7 FBS-vs-FBS games.
- For each weeks 8-14 game: residual = actual margin minus predicted margin, from each team's side.
- D_t = the team's mean residual. Teams need at least 3 games in each half.

**Primary.**
- Within 2026: OLS of D_t on blue4 (standardised within season), power flag, and first-half rating, the last as a
  control for regression to the mean.
- Quantity: the blue4 coefficient. Team bootstrap, 2,000 reps, seed 20261229.

**Rule.**
- Supported (talent related to 2026 departures) if the 95% CI excludes 0.
- Contradicted if the CI lies within -0.75 to +0.75 points per SD.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- The same model pooled over 2019-2024, with season fixed effects.
- The power coefficient.
- SD of D_t per season.

**Limits.** No web, no CFBD.
