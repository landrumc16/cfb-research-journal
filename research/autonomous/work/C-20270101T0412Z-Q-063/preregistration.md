# C-20270101T0412Z-Q-063 preregistration (desk B, 2027-01-01, before any volatility statistic is computed)

**Question.** Did weekly-updated FBS ridge ratings change more from week to week in 2026 than in 2016-2024? Weeks 5-14,
regular season. 2025 is never loaded. League level only: no team names are written.

**Data.**
- games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py.
- For each season and week w from 5 to 15: ratings R_w from all FBS-vs-FBS games in weeks before w. Ridge penalty 1.0,
  home edge fitted. R_15 therefore uses games through week 14.

**Volatility.**
- For each transition w to w+1 (w = 5 to 14), take the FBS teams that played an FBS game in week w and are rated in
  both R_w and R_w+1.
- Compute |R_w+1(t) - R_w(t)| for each.
- V = mean over those team-weeks per season.

**Primary.** 2026 V against the 2016-2024 range. Interval for 2026: bootstrap over the 10 transitions (week blocks),
2,000 reps, seed 20270101.

**Rule.**
- Supported (more volatile) if the 2026 CI lower bound exceeds the 2016-2024 maximum.
- Contradicted if the 2026 point estimate is at or below the 2016-2024 maximum.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- V divided by the SD of end-of-season ratings (R_15) in the same season.
- V for transitions 5-9 against 10-14.

**Limits.** No web, no CFBD.
