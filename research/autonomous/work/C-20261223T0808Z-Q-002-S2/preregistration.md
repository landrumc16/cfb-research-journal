# Preregistration: C-20261223T0808Z-Q-002-S2 (committed and pushed before any outcome is computed)

Question: Is the first-year offensive decline larger when the prior season ended with an in-season firing or interim
coach than after an off-season departure?

Data and sample: exactly the Q-002 sample (research/autonomous/work/C-20261214T0414Z-Q-002/decline.py): FBS
team-seasons, targets 2017-2024 (priors 2016-2023), regular season only (R-POST), 2025 never loaded; outcome
opponent-adjusted points-per-drive percentile (ppd_adj_pct; drive_pts and drives are unaffected by the known
drive_plays defect); an unambiguous dominant coach in the target season, with either a tenure start (change) or
same-coach continuity. Returning-production filter as in Q-002, so rows match.

Proxy for the prior season's ending (research/v6/foundation.json.gz, coaching.reported_assignments of season s-1):
- INS (in-season change or interim): the source lists two or more head coaches for s-1;
- OFF (off-season departure): it lists one.
Limitation stated in advance: the proxy cannot tell a mid-season firing from an interim who coached only the bowl
after the coach left, and the source's counts may include the bowl game (used here only as a coaching label, never
as a game result). Change rows whose s-1 count is missing are dropped and counted.

Model: ppd ~ 1 + prior ppd + INS + OFF (continuity is the baseline). Quantity: D = c_INS - c_OFF.
Team-clustered bootstrap, 2,000 reps, seed 20261223, 95% percentile intervals.
Verdict (H: the decline is larger after INS): supported if D < 0 and its CI is entirely below 0; contradicted if the
CI is entirely above 0; inconclusive otherwise.
Secondary (descriptive, no verdict): (a) INS split by whether s-1 still had an unambiguous dominant coach
(late change, e.g. final games or bowl) or not (substantial mid-season split); (b) the same model adding Q-002's
returning-production share; (c) targets excluding 2020 and 2021; (d) adjusted passing success percentile as outcome.
