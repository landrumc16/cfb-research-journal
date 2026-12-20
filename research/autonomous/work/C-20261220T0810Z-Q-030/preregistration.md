# Q-030 preregistration (committed and pushed before any result is computed)

Question: how much of the week-to-week movement in published rankings is explainable by rating uncertainty alone, and
how stable are rating-defined tiers from week to week and season to season (2016-2024, 2026; 2025 excluded)?

Scope stated in advance (from structure inspection only; no rating value compared or analysed):
 - No published weekly rankings or model ratings are retained for 2016-2024 (research/v6/incumbent-baseline.json:
   historical replay unavailable; the v8 replay holds per-game gaps only, which cannot give full weekly ratings). That
   part, and season-to-season tier stability, are unknown [U].
 - 2026: the workbook snapshot (research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz) RatingHistory
   sheet holds the production model's rating per team per week for weeks 1-7 and 9-13 (week 8 absent; 136-138 teams).
   This is the published model's own weekly rating. The published ranking orders by a rank score (projected wins +
   rating); weekly rank scores are not retained, so order here is by RATING. Stated as such.

Data: RatingHistory (weeks 4-7, 9-13 used: both teams need >= 3 completed games for the uncertainty term);
data/season-2026-report.json schedule (completed regular-season games by week, for games played per team) and final
ratings (for the residual SD). Postseason not used (R-POST); no 2025 data.

Uncertainty: s = residual SD of margin over completed FBS-vs-FBS regular-season games using the report's final ratings
and its 3.0 home edge (neutral 0); SE_i(w) = s / sqrt(games played by team i through week w, any opponent).
Comparisons: consecutive available weeks (4-5, 5-6, 6-7, 7-9, 9-10, 10-11, 11-12, 12-13), teams present in both.
Flip: a pair of teams whose rating order differs between the two weeks. A flip is "within uncertainty" if at the earlier
week |r_i - r_j| < 1.96 * sqrt(SE_i^2 + SE_j^2).
Primary statistic: share of all flips (pooled over intervals) that were within uncertainty. Team-cluster bootstrap
(resample teams; pairs among resampled teams), 2,000 reps, seed 20261220.
H: most week-to-week order changes are within the ratings' uncertainty.
 - supported    : share >= 0.80 and CI lower bound > 0.50
 - contradicted : CI upper bound < 0.50
 - inconclusive : otherwise
Descriptive: flips by interval; for the top 25 at the earlier week, the share of rank changes of 3+ places; tiers at
each week (walk down the rating order, start a new tier when a team is more than 1.96 SE_diff below the current
tier's top team) and the share of teams whose tier label (1st, 2nd, ... tier) is the same in the next available week.
Association only.
