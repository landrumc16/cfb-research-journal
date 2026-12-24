# C-20261224T1225Z-Q-032 preregistration (desk B, 2026-12-24, before any persistence statistic is computed)

**Question.** Do field-goal points over expectation (FG POE) and net return-touchdown points per game persist from one
FBS regular season to the next? Pairs run 2016->2017 through 2023->2024. 2025 is never opened. Regular season only.

**Already seen.** The desk B review of C-20261224T0008Z-Q-023-S1 computed both measures within seasons, as season-level
regressors of margin. No cross-season statistic has been computed.

**Data.**
- data/knowledge/acquired/special_teams_plays-{2016..2024}.json, regular-season-only scope (owner decision D4,
  production commit 8dfb7b21). The script asserts season_types == ['regular'].
- Games per team: FBS team rows in research/v8/team-games/{s}.json.gz with season_type regular.

**Measures (per team-season).**
- FG POE per game = 3 x sum over bins (under 30, 30-39, 40-49, 50+) of (made - attempts x that season's league make
  rate in the bin), divided by games.
- Net return-TD points per game = 7 x (kickoff + punt return TDs - kickoff and punt return TDs allowed - fg_block_td_allowed),
  divided by games.
- Sample: teams present in both seasons of a pair.

**Statistics.**
- For each measure: Pearson r between season s and s+1, pooled over pairs.
- Team-clustered bootstrap, 2,000 reps, seed 20261224.
- Classification per measure:
  - persistent if the 95% CI lower bound > 0;
  - negligible if the CI upper bound < 0.20;
  - unclear otherwise.

**Verdict.**
- Supported (both persist) if both are persistent.
- Contradicted if both are negligible.
- Mixed if one is persistent and the other negligible.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- (a) Shrinkage slope: OLS of s+1 on s, per measure.
- (b) Benchmark r for offensive success rate (off.succ / off.plays, same rows).
- (c) Excluding pairs that touch 2020.
- (d) FG POE per attempt (instead of per game).

**Limits.** No web, no CFBD, no person-level data. Kicker identity and continuity are not retained and stay unknown.
