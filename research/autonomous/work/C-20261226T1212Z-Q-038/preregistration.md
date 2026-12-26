# C-20261226T1212Z-Q-038 preregistration (desk B, 2026-12-26, before any rest statistic is computed)

**Question.** Is the margin residual against the v8 replay's calibrated gap related to the rest-day difference between
the teams? Regular season 2017-2024, weeks 4-14. 2025 is never opened. Postseason is not used.

**Data.**
- Matched gap records and calibration from C-20261224T1608Z-Q-033/st_gap.py (imported without its output step):
  home margin = a + b x gap, by OLS on all matched 2017-2024 records. The residual is taken from the home side.
- Rest days for each team = days between this game's date and the team's previous regular-season game that season,
  from research/v8/team-games/{s}.json.gz dates. Previous games against FCS opponents count.
- A team's first game of the season has no rest value, and its games are excluded.

**Rest categories.**
- Short: under 6 days.
- Normal: 6-12 days.
- Bye: 13 or more days.

**Primary.**
- R = home rest - away rest, in days, capped at +/-14.
- OLS of the residual on R, with intercept, over weeks 4-14 games with both rest values.
- Quantity: the coefficient per 7 days.
- Season-block bootstrap (whole seasons resampled, calibration refitted), 2,000 reps, seed 20261226.

**Rule.**
- H: the gap misses rest, so the residual rises with the home rest advantage.
- Supported if the 95% CI is entirely above 0.
- Contradicted if it is entirely below 0.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- (a) Mean residual from the rested side when one team has a bye and the other normal rest.
- (b) Mean residual from the short-week side when one team is on a short week and the other normal rest.
- (c) Counts per category pair.
- (d) Season-to-date replay ratings may partly reflect earlier byes. No adjustment is made, and this is reported as a
  limitation.

**Limits.** Retained data only. No web, no CFBD.
