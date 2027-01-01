# C-20270101T1212Z-Q-063-S1 preregistration (desk B, 2027-01-01, before any residual is computed)

**Question.** Was game-level noise larger in 2026, relative to the spread of team strength, than in 2016-2024?
FBS-vs-FBS regular season. 2025 is never loaded. League level only.

**Data.**
- games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py.
- Per season: full-season ridge ratings (penalty 1.0, home edge fitted).
- For each game, refit the same model without that game and record e = margin - (h x home + r_home - r_away).

**Measures per season.**
- SD(e).
- SD of the full-season team ratings, SD(r).
- Noise ratio N = SD(e) / SD(r).

**Primary.** The 2026 N against the 2016-2024 range. Interval for 2026: bootstrap of game residuals (ratings fixed),
2,000 reps, seed 20270101.

**Rule.**
- Supported (noisier relative to strength) if the 2026 CI lower bound exceeds the 2016-2024 maximum.
- Contradicted if the 2026 point estimate is at or below the 2016-2024 maximum.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- Raw SD(e).
- SD(r).
- Mean points per team-game, as context for scale.

**Limits.** No web, no CFBD.
