# C-20261227T2012Z-Q-043-S1-S1 preregistration (desk B, 2026-12-27, before any similar-strength estimate is computed)

**Question.** Does the 2026 non-conference home edge (FBS-vs-FBS regular season) shrink when ratings are fitted
without shrinkage, or when only non-conference games between teams of similar season strength are used? The comparison
is with 2016-2024. 2025 is excluded.

**Part 1 is already answered, and is cited, not repeated.** Desk A's review of C-20261227T1212Z-Q-043-S1
(reviews/R-C-20261227T1212Z-Q-043-S1.json, review_checks.json) found the following at rating penalty 0.01:
- 2026 non-conference home edge: 4.29, against 7.21 at penalty 1.0;
- 2016-2024 range: -1.07 to 3.0.

So this cycle runs only Part 2.

**Part 2 (this cycle).**
- Data: games() from C-20261223T1608Z-Q-025-S1/replay.py and the conference tagging of C-20261227T1212Z-Q-043-S1.
- For each non-conference game at a true home site, refit that cycle's split-home ridge model (rating penalty 1.0)
  without that game. d = R_home - R_away from that fit, excluding home terms.
- Similar strength means |d| < 10.
- Estimate: h_sim(s) = mean over those games of (margin - d).
- Interval: bootstrap of h_sim over the season's selected games, 2,000 reps, seed 20261227.

**Rule.**
- Supported (the 2026 non-conference figure is largely a mismatch artefact) if the 2026 h_sim point estimate lies within
  the 2016-2024 range of h_sim and below 7.21.
- Contradicted if the 2026 h_sim 95% CI lies entirely above the 2016-2024 maximum h_sim.
- Inconclusive otherwise.

**Secondaries.**
- h_sim per season, with counts.
- The same with rating penalty 0.01.

**Limits.** No web, no CFBD.
