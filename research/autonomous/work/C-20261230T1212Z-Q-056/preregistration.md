# C-20261230T1212Z-Q-056 preregistration (desk B, 2026-12-30, before any schedule statistic is computed)

**Question.** How strongly did FBS teams' 2026 schedule strength vary across teams, compared with 2016-2024? Did the
spread widen after the 2024 conference realignment? Regular season. 2025 is never loaded. League-level only: no team
is named in any output.

**Data.**
- games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py.
- Per season: ridge ratings (penalty 0.01, home edge fitted) on FBS-vs-FBS games.
- Schedule strength SS(t) = mean rating of the FBS opponents team t played. Teams need at least 6 FBS-vs-FBS games.

**Primary.**
- SD of SS across teams per season.
- Interval for 2026: game bootstrap, refitting ratings each rep. 2,000 reps, seed 20261230.

**Rule.**
- Supported (2026 spread wider) if the 2026 SD's 95% CI lower bound exceeds the 2016-2024 maximum.
- Contradicted if the 2026 point estimate lies within or below the 2016-2024 range.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- SD of SS for each season, giving the 2023-to-2024 step.
- Ratio of SD(SS) to SD(team ratings).
- The share of variance in SS between conferences, as a measure of how much of the spread is conference-driven.

**Limits.** No web, no CFBD.
