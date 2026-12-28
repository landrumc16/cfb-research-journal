# C-20261228T0412Z-Q-044 preregistration (desk B, 2026-12-28, before any season score is computed)

**Question.** How predictable were 2026 FBS-vs-FBS regular-season results from season-to-date information, compared
with 2016-2024? The tool is the C-20261223T1608Z-Q-025-S1 independent replay, which has no prior for 2026. 2025 is
never loaded. Postseason is not used.

**Like-for-like design.** 2026 has no preseason prior, because 2025 is reserved. The primary therefore runs the replay
without a prior for every season.
- games(), ridge() and Phi() are imported from replay.py, without its output step.
- Ridge penalty 3.0 toward 0, and p = Phi(m/16), as in that replay.
- Week w's games are predicted from games before week w.
- Scores cover weeks 5-14.

**Measures per season (weeks 5-14).**
- Brier score.
- Mean absolute margin error |actual margin - m|.

**Primary.** The 2026 no-prior Brier score against the 2016-2024 no-prior range of season Brier scores.
- Interval for 2026: bootstrap over (week) blocks of 2026 games, 2,000 reps, seed 20261228.

**Rule.**
- Supported (2026 was notably different) if the 2026 95% CI lies entirely outside the 2016-2024 range.
- Contradicted if the 2026 point estimate lies inside the range.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- MAE, judged by the same rule.
- The with-prior 2016-2024 values, which are not comparable with 2026.
- Mean absolute actual margin per season, as a difficulty indicator.

**Limits.** No web, no CFBD.
