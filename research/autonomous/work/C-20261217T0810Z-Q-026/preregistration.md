# Q-026 preregistration (committed and pushed before any result is computed)

Question: for adjacent pairs in the published 2026 rankings, which ranking-score components most often decide the
order of the two teams, and how often is the order within the components' own uncertainty?

Seen before writing this: the report's keys, and the first two ranking rows (Georgia, Utah) with their
ranking_explanation (wins_contribution, rating_contribution, tie_break_contribution; scope "standardized projected wins
and rating; no separate SOS attribution"). No pair statistic was computed.

Data (retained only; no web, no CFBD): data/season-2026-report.json (production overlay; generated 2026-12-15, data to
2026-12-14), rankings (138 teams) and schedule (completed games). Regular-season results only; no postseason game had
been completed in the file's data; any game not marked completed is ignored (R-POST). 2025 not loaded.

Pairs: ranks k and k+1, k = 1..137 (h = higher-ranked, l = lower). D_w = wins_contribution(h) - wins_contribution(l),
D_r = rating_contribution(h) - rating_contribution(l), D_t = tie-break difference, D = D_w + D_r + D_t.
Deciding component, per pair:
 - "rating decided": D_r > 0 and D_w <= 0 (rating outweighs a wins edge for the lower team, or wins are level)
 - "wins decided":   D_w > 0 and D_r <= 0
 - "both, rating led" / "both, wins led": both > 0, larger one named
 - "tie-break": D_w + D_r <= 0 and D > 0
Uncertainty. The report publishes none. Approximation: with the report's ratings and home edge (3.0; neutral 0),
residual SD s of margin over completed FBS-vs-FBS games in the schedule; SE(rating_i) = s / sqrt(n_i), n_i = team's
completed FBS-vs-FBS games; k = slope of rating_contribution on rating over the 138 teams;
SE(D) = k * sqrt(SE_h^2 + SE_l^2). Projected wins are taken as fixed (regular season complete). A pair is "within
uncertainty" if |D| < 1.96 * SE(D); also reported at 1 SE.

Hypothesis H: the rating component decides adjacent order more often than wins (pairs where rating decided or led
exceed half), and most adjacent orders are within the components' uncertainty (> half of pairs at 1.96 SE).
 - supported    : both hold
 - contradicted : neither holds
 - mixed        : exactly one holds
Descriptive: the same in the top 25 pairs; median |D| / SE(D); counts of pairs whose order flips if wins
contributions were ignored. The SE is an approximation that ignores the rating's shrinkage toward its prior and
opponent-estimation error; stated as such.
