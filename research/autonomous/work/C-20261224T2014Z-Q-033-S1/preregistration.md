# C-20261224T2014Z-Q-033-S1 preregistration (desk B, 2026-12-24, before any late-game statistic is computed)

**Question.** Is the replay's power-side residual against Group of Five opponents (about 4 points, weeks 4-14,
2017-2024) concentrated late in games? The measure is the team-game late_plays / late_succ fields, relative to each
team's own season rates. Regular season only. 2025 is never opened.

**Measurement limit, stated in advance.** late_plays and late_succ count only 4th-quarter or overtime plays with the
score within 8 points (production definition, src/cfb_analytics/v8_sources.py). They exist only for games that were
close late. Depth in lopsided games cannot be measured with retained data, and halves or quarter scores are not
retained.

**Sample.**
- C-20261224T1608Z-Q-033's power-vs-Group-of-Five game selection: AAC, C-USA, MAC, MW and Sun Belt; cross-conference;
  weeks 4-14; 2017-2024; replay gap present. Reused by importing st_gap.py's row, calibration and selection code,
  without its output step.
- A game enters the primary only if both offenses have late_plays >= 5 in it.

**Measures.**
- Rates per team-game: late SR = late_succ / late_plays; overall SR = succ / plays.
- Season baselines are leave-this-game-out: the team's other FBS regular-season games that season, summed.
- Late excess = game late SR - season late SR (other games with late plays). Overall excess = game SR - season SR.
- D_late = power late excess - Group of Five late excess.
- D_all = power overall excess - Group of Five overall excess.

**Primary.** C = mean over games of (D_late - D_all). Season-block bootstrap (whole seasons resampled), 2,000 reps, seed
20261224.

**Rule.**
- Supported (the power edge is concentrated late) if the 95% CI of C is entirely above 0.
- Contradicted if it is entirely below 0.
- Inconclusive otherwise.
- Suspended if fewer than 30 games qualify.

**Secondaries (descriptive).**
- (a) Mean power-side residual in qualifying (close-late) games vs other selected games, and the share of the total
  residual from close-late games.
- (b) Mean D_late.
- (c) Mean D_all.
- (d) A late_plays >= 1 threshold.

**Limits.** Retained data only. No web, no CFBD.
