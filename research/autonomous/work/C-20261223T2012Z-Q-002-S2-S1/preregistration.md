# C-20261223T2012Z-Q-002-S2-S1 preregistration (desk B, 2026-12-23T20:13Z, before any analysis)

**Question.** Among off-season head-coach changes (one head coach listed for the prior season), is the year-1 offensive
decline larger when the prior season's offense was in the top third than otherwise? Top third is a proxy for a
successful coach hired away; departure reasons are not retained. Targets 2017-2024, regular season, 2025 never loaded,
postseason results not used.

**Sample.** The 974 rows rebuilt by C-20261223T0808Z-Q-002-S2's interim.py, imported without letting it rewrite its
output. OFF rows are split into OFF_top (prior ppd_adj_pct >= 66.67) and OFF_rest. INS and continuity rows stay as in
the origin.

**Model.** ppd percentile ~ prior ppd percentile + INS + OFF_top + OFF_rest, by OLS, with continuity as baseline.
Team-clustered bootstrap, 2,000 reps, seed 20261223.

**Hypothesis and rule.** H: D = c(OFF_top) - c(OFF_rest) < 0.
- Supported if the 95% CI of D is entirely below 0.
- Contradicted if it is entirely above 0.
- Inconclusive otherwise.

**Threat named in advance.** Top-third teams regress toward the mean more than a single linear slope may capture.
Secondary (a) therefore adds a quadratic prior term, plus a separate model with top-third continuity teams as their own
indicator, comparing OFF_top with continuity teams that started from the same top third.

**Preregistered secondaries.**
- (a) as above;
- (b) add returning production (percentPPA);
- (c) exclude 2020-21 targets;
- (d) adjusted passing success as the outcome.

The primary rule alone decides the verdict.

**Limits.** No web requests, no CFBD calls, retained data only. Depth 2: no further secondary questions will be added.
