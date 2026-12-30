# C-20261230T2012Z-Q-056-S1 preregistration (desk B, 2026-12-30, before any decomposition is computed)

**Question.** How much of the 2026 change in FBS schedule-strength spread, relative to 2023, comes from conference
games versus non-conference scheduling? Regular season. 2025 is never loaded. League-level only.

**Context, cited and not repeated.** Desk A's review of C-20261230T1212Z-Q-056 found the 2026 widening depends on the
rating penalty. The SD of schedule strength was:
- 9.27 at penalty 0.01;
- 6.37 at 1.0;
- 4.01 at 3.0;
against 2016-2024 maxima of 7.93, 6.02 and 4.16.

So this cycle runs at all three penalties, and the queued counterfactual is replaced by a direct decomposition.

**Decomposition.**
- For each team: SS = (n_c / n) x C + (n_n / n) x N.
  - C = mean rating of conference opponents.
  - N = mean rating of non-conference FBS opponents.
  - Conference games are same team_conf, not FBS Independents. Independents count as non-conference.
- Var(SS) = Var(a) + Var(b) + 2 Cov(a, b), with a = (n_c / n) C and b = (n_n / n) N.
- Conference share of a variance change dV: (dVar(a) + dCov(a, b)) / dV.
- Ratings: ridge per season at each penalty, FBS-vs-FBS games, teams with 6+ FBS games, as in Q-056.

**Primary.** For each penalty: dV = Var(SS, 2026) - Var(SS, 2023), and the conference share.

**Rule.**
- Supported (driven by conference games) if dV > 0 at all three penalties and the conference share exceeds 0.5 at all
  three.
- Contradicted if dV > 0 at all three and the conference share is below 0.5 at all three.
- Inconclusive otherwise, including any penalty with dV <= 0, where there is nothing to decompose.

**Secondaries (descriptive).** The same decomposition for 2024 against 2023, and the components per season.

**Limits.** No web, no CFBD.
