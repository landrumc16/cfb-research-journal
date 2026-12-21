# C-20261221T0408Z-Q-002-S1 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question: does returning passing production (quarterback continuity, percentPassingPPA) explain more of the first-year
offensive decline after a head-coach change than total returning production?

Seen before (internal, context only): C-20261214T0414Z-Q-002 (upheld) on opponent-adjusted points-per-drive percentile:
change coefficient -7.0 (M0) and -5.6 with total returning PPA; its review added returning passing share as an
exploratory control (-5.64). Desk A's 2026-12-21 notice reports that 24% of 2016-2024 team-game rows have drive_plays
above 1.2 x plays, so drive-based outcomes may be affected. This cycle therefore uses an outcome built without drive
fields, and the earlier points-per-drive result is not re-used.

Data. research/v8/team-games (regular season, FBS vs FBS, has_plays, >= 30 rush + dropback); targets 2017-2024 with
prior seasons 2016-2023; 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). Coaching: research/v6/
foundation.json.gz (unambiguous dominant coach in s and s-1; change = not the same coach). Returning production:
data/knowledge/acquired/returning-YYYY.json (percentPPA = total, percentPassingPPA = passing), 2017-2024 only.
Outcome y_s: opponent-adjusted offensive success rate (per-season additive OLS of game success rate = league + offense
team - defense opponent; teams with >= 6 games), as a within-season percentile; y_{s-1} the same for the prior season.

Models (OLS, same rows throughout; team-clustered bootstrap 2,000 reps, seed 20261221):
 M0: y_s ~ y_{s-1} + change                     (c0 = change coefficient)
 MT: M0 + ret_total (percentage points)          (cT)
 MP: M0 + ret_pass (percentage points)           (cP)
 Shares absorbed: A_T = 1 - cT/c0, A_P = 1 - cP/c0; D = A_P - A_T.
Decision rule (H: "returning passing production explains more of the decline than total returning production"):
 - supported    : D CI lower bound > 0
 - contradicted : D CI upper bound < 0
 - inconclusive : otherwise (including if c0's CI includes 0, which makes the shares unstable; reported as such)
Descriptive: c0, cT, cP with CIs; coefficients of ret_total and ret_pass; a model with both; results without targets
2020-2021. Association only; returning production may itself be affected by the coaching change.
