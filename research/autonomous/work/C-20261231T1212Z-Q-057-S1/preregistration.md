# C-20261231T1212Z-Q-057-S1 preregistration (desk B, 2026-12-31, before any conference-level statistic is computed)

**Question.** Did the spread of FBS conference-average strength rise from 2016-2024 to 2026? Is any rise robust to the
rating penalty and to a split-half noise correction? Regular season, FBS-vs-FBS. 2025 is never loaded. League level
only.

**Context.** Desk A's review of C-20261231T0412Z-Q-057 found the realignment counterfactual order-dependent. This cycle
measures conference divergence directly.

**Data.**
- games(), ridge() and conf() from C-20261230T1212Z-Q-056/schedule.py, imported without its output.
- Per season and penalty (0.01, 1.0, 3.0): ridge ratings with the home edge fitted.
- Conference mean = mean rating of the conference's teams. FBS Independents are excluded. Only conferences with at
  least 8 teams count.

**Between-conference spread B.** SD of conference means, each conference weighted by its number of teams.

**Noise correction.**
- 20 random half-splits of each season's games (seed 20261231 + season).
- In each split, refit on each half and correlate the two halves' conference means.
- Reliability rel = 2r / (1 + r), using the mean r over the 20 splits.
- Corrected B* = B x sqrt(rel). If rel <= 0, B* is undefined.

**Primary.** B* for 2026 against the 2016-2024 range, at each penalty.

**Rule.**
- Supported (conferences diverged in 2026) if 2026 B* exceeds the 2016-2024 maximum at all three penalties.
- Contradicted if 2026 B* lies within the 2016-2024 range at all three.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- Uncorrected B, rel, and the number of conferences per season.
- Cross-conference FBS game counts per season, since they drive identification.

**Limits.** No web, no CFBD.
