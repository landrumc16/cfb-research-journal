# Preregistration: C-20270101T2007Z-Q-066 (desk B, 2027-01-01; committed and pushed before any link count or correlation is computed)

**Question.** Across 2016-2024 and 2026 (2025 never loaded), does the number of early cross-conference FBS-vs-FBS games
relate to how well the no-prior replay forecast weeks 5-8, and was 2026 low on early cross-conference links?
League level only; no team names written.

**Known before this cycle.** Desk A's review of C-20261230T1212Z-Q-056 counted 188 cross-conference FBS games in the whole
2026 regular season against 197-212 in other full seasons (59 in 2020). Weeks 1-4 counts have not been computed.
C-20261228T0412Z-Q-044 gave weeks 5-14 no-prior Brier by season (2026 worst, 0.2123). C-20270101T1608Z-Q-065 found weeks 1-4
ratings the least informative about weeks 10-14 in 2026, within sampling noise.

**Data and code.** games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py and the no-prior replay loop of
C-20261228T0412Z-Q-044/predictability.py (re-implemented identically: penalty 3.0, fixed home edge 2.5 when no
past games, probability Phi(margin/16), ties dropped). Conference: team_conf in research/v8/team-games/{s}.json.gz
for FBS teams. An FBS independent counts as its own conference (so every game involving one is cross-conference).

**Measures per season.**
- L = number of FBS-vs-FBS regular-season games in weeks 1-4 between teams of different conferences.
- Secondaries: L as a share of all weeks 1-4 FBS-vs-FBS games; number of distinct conference pairs with at least one
  such game.
- B = no-prior replay Brier for FBS-vs-FBS games in weeks 5-8.
- Secondary: B separately for cross-conference and same-conference games in weeks 5-8.

**Rule.** H: seasons with fewer early cross-conference links had weaker weeks 5-8 forecasts, and 2026 had few links.
- Full seasons = 2016-2019, 2021-2024 and 2026 (2020 reported but excluded from the rank and the correlation because its
  schedules were largely conference-only).
- Supported if (a) 2026 has the lowest L among the nine full seasons and (b) Spearman rho(L, B) across the nine full
  seasons is at or below -0.5.
- Contradicted if 2026 is not among the three lowest L of the nine full seasons, or rho is at or above 0.
- Inconclusive otherwise.
- Descriptive: rho with 2020 included; rho without 2026; a permutation p-value (10,000 shuffles, seed 20270101).

**Limits.** No web, no CFBD, no reserved samples. Nine data points: any correlation is descriptive, not causal.
