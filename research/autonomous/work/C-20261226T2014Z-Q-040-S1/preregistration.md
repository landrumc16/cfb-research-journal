# C-20261226T2014Z-Q-040-S1 preregistration (desk B, 2026-12-26, before any per-conference statistic is computed)

**Question.** Was the 2026 drop in FBS rushing explosive rate broad across conferences or concentrated in a few? And
did drives per game fall league-wide or only in some conferences? The comparison is 2016-2024 against 2026, regular
season. 2025 is never opened. The work is descriptive.

**Data.**
- Source: research/v8/team-games/{s}.json.gz, regular season, FBS-vs-FBS rows, the same row filter as
  C-20261226T1608Z-Q-040/environment.py.
- Rushing explosive rate = sum off.rush_expl / sum off.rush. Production definitions apply: rush of 10+ yards; garbage
  time excluded from rush counts.
- Drives per game = mean off.drives over team-games with drive data.
- Conference = the team's team_conf in that season. FBS Independents are reported but not counted as a conference.

**Primary (rushing explosive rate).**
- For each conference with at least 8 FBS teams in 2026, compare its 2026 rate with its own 2016-2024 mean, over the
  seasons it existed with at least 8 teams.
- Share S = fraction of those conferences whose 2026 rate is below their 2016-2024 mean.

**Rule.**
- Supported (broad) if S >= 0.75.
- Contradicted (concentrated) if S <= 0.50.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- (a) The same share and per-conference table for drives per game.
- (b) Within-team: among teams present in both 2024 and 2026, the share whose rushing explosive rate fell, with a
  sign-test p-value.
- (c) Each conference's 2026 value against its 2016-2024 minimum and maximum.

**Limits.** No web, no CFBD.
