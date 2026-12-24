# C-20261224T0412Z-Q-029-S1 preregistration (desk B, 2026-12-24T04:13Z, before any residual is computed)

**Question.** Using the v8 incumbent-method replay's own pregame gaps (research/v8/challenger-features.json.gz, field
x.gap, an as-of snapshot from games strictly before each week), do cross-conference games show the conference pattern
seen in C-20261220T0009Z-Q-029's descriptive residuals? That pattern was power conferences beating their gap and Group
of Five teams falling short. Targets are 2017-2024 regular season only. 2025 is never loaded (records with season 2025
are dropped on read). Postseason is not used.

**Already seen.** Only counts of gap records by season and week: gaps start around week 4-5 and none exist for weeks
1-3. No margins or residuals have been examined.

**Sample.**
- Gap records for seasons 2017-2024 whose game_id appears in research/v8/team-games/{season}.json.gz as a regular-season
  game between two FBS teams.
- Conferences are team_conf from team-games for that season.
- Cross-conference means the two teams have different team_conf; FBS Independents count as their own group.
- Power or Group of Five status comes from the records' home_power / away_power flags.

**Calibration.** Home margin = a + b*gap, fitted by OLS on all gap records (all weeks, conference and non-conference) in
2017-2024. Residual = margin - fitted.

**Primary.** Power-vs-Group-of-Five cross-conference games in weeks 4-6. Statistic M is the mean residual from the power
team's side. Game-level bootstrap with 2,000 reps, seed 20261224, refitting a and b in each rep.

**Rule.**
- Supported (the pattern replicates on the replay's own gaps) if the 95% CI of M is entirely above 0.
- Contradicted if it is entirely below 0.
- Inconclusive otherwise.

If fewer than 30 primary games exist, the verdict is suspended for lack of sample, with secondary (a) reported as
descriptive.

**Secondaries (descriptive; they do not decide the verdict).**
- (a) The same M for power-vs-Group-of-Five games in weeks 4-14. Late-season non-conference games are included.
- (b) Mean residual by conference over all weeks-4-14 cross-conference games, and its correlation with Q-029's
  descriptive conference residuals: Big 12 +10.8, Big Ten +8.3, Mid-American -11.4, Conference USA -5.3, plus the
  others in that cycle's output.
- (c) M in weeks 4-6 with 2020 excluded.

**Limits.** Retained data only. No web requests. No CFBD calls.
