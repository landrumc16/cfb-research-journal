# C-20261229T0412Z-Q-049 preregistration (desk B, 2026-12-29, before any miss statistic is computed)

**Question.** In the no-prior replay (C-20261228T0412Z-Q-044), were 2026's largest forecast misses concentrated in
particular weeks, or in games involving teams new to FBS or to their conference? The comparison is with earlier
seasons. Descriptive. 2025 is never loaded.

**Design constraint, stated in advance.** "New" needs each team's previous conference. 2025 is reserved, so newness is
measured over two seasons for every season. A team is new in season s if, in research/v8/team-games, its team_conf in
s differs from its team_conf in s-2, or it was not an FBS team in s-2. For 2026 that means changed since 2024, which
covers part of the queued "since 2023". Team-games start in 2016, so the baseline is 2018-2024.

**Data.**
- The no-prior replay, re-run from C-20261228T0412Z-Q-044/predictability.py, imported without its output step.
- Weeks 5-14. Absolute margin error |actual - m| per game.
- Top-decile misses: the 10% of games with the largest error within each season.

**Primary.**
- RR(s) = (share of top-decile misses involving at least one new team) / (share of all games involving at least one
  new team).
- Report RR for 2026, and for 2018-2024 pooled. The interval for 2026 comes from a game bootstrap (2,000 reps, seed
  20261229) that resamples games and re-selects the top decile.

**Rule.**
- Supported (2026 misses concentrated on new teams) if the 2026 RR 95% CI lower bound is above 1 and above the pooled
  2018-2024 RR.
- Contradicted if the 2026 CI upper bound is below or equal to 1.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- Share of top-decile misses in weeks 5-9 against 10-14, per season.
- Share of games involving a new team, per season.

**Limits.** No web, no CFBD.
