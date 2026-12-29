# Preregistration: C-20261229T0008Z-Q-048 (committed and pushed before any margin statistic is computed)

Question: was the narrow 2026 spread of FBS-vs-FBS game margins concentrated in conference games or in non-conference
games? SD and mean absolute margin by game type, 2016-2024 and 2026 regular season.

Data: research/v8/team-games/{2016..2024,2026}.json.gz, regular season, FBS vs FBS, one row per game (home row, or the
alphabetically first team at neutral sites). Conference game: both teams share a team_conf other than FBS
Independents (as in C-20261227T1212Z-Q-043-S1). 2025 never opened; postseason excluded.
Per season and game type: SD of the home-minus-away margin, and mean absolute margin.
"Narrow" for a game type: the 2026 SD is below the 2016-2024 minimum SD for that type.
Verdict (H: the narrow spread was concentrated in conference games): supported if conference games are narrow and
non-conference games are not; contradicted if non-conference games are narrow and conference games are not; mixed if
both are narrow; inconclusive if neither is.
Secondary (descriptive): game bootstrap CIs (2,000 reps, seed 20261229) for 2026 SDs; game counts; mean absolute
margin comparisons.
