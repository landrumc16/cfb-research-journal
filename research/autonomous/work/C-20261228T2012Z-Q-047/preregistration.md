# C-20261228T2012Z-Q-047 preregistration (desk B, 2026-12-28, before any upset rate is computed)

**Question.** Did 2026 have more FBS upsets by a fixed pregame measure than 2016-2024? Weeks 5-14, regular season.
2025 is never opened.

**Data and measure.**
- Source: research/v8/team-games/{s}.json.gz, regular season, FBS-vs-FBS rows.
- For each team and week w: the season-to-date scoring margin per game, M = mean(pf - pa) over its FBS-vs-FBS games in
  weeks before w. Schedule-unadjusted. Games against FCS opponents are excluded from M.
- A game in weeks 5-14 enters if both teams have at least 2 prior FBS-vs-FBS games, M differs between them, and the
  game is not tied.
- Upset: the team with the lower M won.
- Each game counts once.

**Primary.** Upset rate U per season. Interval for 2026: (week) block bootstrap, 2,000 reps, seed 20261228.

**Rule.**
- Supported (more upsets in 2026) if the 2026 95% CI lower bound exceeds the 2016-2024 maximum.
- Contradicted if the 2026 point estimate lies within or below the 2016-2024 range.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- U when the lower-M team was at home, away, or at a neutral site.
- U in games where the M difference was 10 points or more.
- U in weeks 5-9 against weeks 10-14.

**Limits.** No web, no CFBD.
