# C-20261227T1212Z-Q-043-S1 preregistration (desk B, 2026-12-27, before any split home-edge estimate is computed)

**Question.** Is the rise in the fitted FBS home edge from 2021 to 2026 present within conference games? Home-and-home
scheduling balances who hosts in those games. Seasons are 2016-2024 and 2026, regular season. 2025 is never loaded.

**Data.** games() from C-20261223T1608Z-Q-025-S1/replay.py, as used by C-20261227T0808Z-Q-043 (imported without its
output step): FBS-vs-FBS regular-season games, with the hfa indicator set to 0 for neutral sites. Each team's
conference is its team_conf in research/v8/team-games/{s}.json.gz. A conference game means both teams share a
team_conf other than FBS Independents.

**Model.** Per season, a ridge fit with team ratings penalised at 1.0, matching Q-043's ridge, and two unpenalised home
terms:
margin = h_conf x hfa x conf + h_non x hfa x (1 - conf) + R_home - R_away.

**Primary.**
- Slope of h_conf on season number over 2021, 2022, 2023, 2024 and 2026 (2026 entered as 2026).
- Bootstrap by resampling games within each season and refitting, 2,000 reps, seed 20261227.

**Rule.**
- Supported (the rise is present within conference games) if the slope's 95% CI is entirely above 0.
- Contradicted if it is entirely below 0.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- h_conf and h_non per season, with intervals.
- The same slope for h_non.
- Mean h_conf over 2016-2020 against 2021-2026.

**Limits.** No web, no CFBD.
