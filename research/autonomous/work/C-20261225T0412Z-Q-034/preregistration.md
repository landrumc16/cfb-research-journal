# C-20261225T0412Z-Q-034 preregistration (desk B, 2026-12-25, before any site-split statistic is computed)

**Question.** Does the power-side residual against Group of Five opponents depend on where the game is played: power
team at home, away, or at a neutral site? The residual is measured against the v8 replay's pregame gaps, weeks 4-14,
2017-2024 regular season. 2025 is never opened.

**Sample.** C-20261224T1608Z-Q-033's power-vs-Group-of-Five selection: AAC, C-USA, MAC, MW and Sun Belt opponents;
cross-conference; replay gap present. That cycle found 82 games. The calibration is the same: home margin = a + b x
gap, by OLS over all matched gap records, 2017-2024. Both are reused by importing st_gap.py's code without its output
step. The power team's site is the team-games site field (home, away or neutral) for that game.

**Primary.** D = M_home - M_away, where M is the mean power-side residual among games in each site group. Season-block
bootstrap (whole seasons resampled, calibration refitted), 2,000 reps, seed 20261225.

**Hypothesis.** H: the residual is larger when the power team is at home, which would mean the replay's home term
understates home edge in these games.

**Rule.**
- Supported if D's 95% CI is entirely above 0.
- Contradicted if it is entirely below 0.
- Inconclusive otherwise.
- Suspended if fewer than 10 games have the power team away.

**Secondaries (descriptive).**
- (a) Counts and M for each site, including neutral.
- (b) The same split against all non-power opponents.
- (c) Across all matched gap records, margin = a + b x gap + c x (true home indicator, neutral = 0), to see whether the
  replay's gaps already carry the full home edge (c near 0).

**Limits.** Retained data only. No web, no CFBD.
