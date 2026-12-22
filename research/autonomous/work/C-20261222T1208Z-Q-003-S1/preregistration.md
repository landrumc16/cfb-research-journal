# C-20261222T1208Z-Q-003-S1 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question: does the first-year run-defense level cost after a head-coach change (about -8 percentile points beyond talent,
C-20261214T1610Z-Q-003) recover in year 2, and is it larger when the inherited defense was strong?

Data: exactly Q-003's run_defense.py defense_table() (regular-season opponent-adjusted rushing success allowed, quality
percentile within season, >= 6 games) and its four-class blue-chip share (blue4, classes s-3..s, exists from 2019);
coaching flags from research/v6/foundation.json.gz (unambiguous dominant coach; consecutive_observed_seasons;
same_dominant_coach_as_prior_season). Seasons 2018-2024 only; 2025 never loaded (R-2025-W6-14); postseason excluded
(R-POST). This cycle uses no drive fields.

Units: windows s-1, s, s+1 with s = 2019-2023 and run-defense quality available in all three.
 - Tenure: tenure year 1 at s and year 2 at s+1 (new coach who stayed two seasons).
 - Comparison: the same unambiguous coach in s-1, s and s+1.
Models (OLS on the same windows; team-clustered bootstrap 2,000 reps, seed 20261222):
 M1: q_s     ~ q_{s-1} + blue4_s     + tenure      -> c1 (year-1 cost on these windows)
 M2: q_{s+1} ~ q_{s-1} + blue4_{s+1} + tenure      -> c2 (level two seasons after the last pre-change season)
 Recovery share R = 1 - c2 / c1.
Decision rule (H: "the year-1 run-defense cost recovers in year 2"):
 - supported    : R CI lower bound > 0.5 (more than half of the cost recovered)
 - contradicted : R CI upper bound < 0.5
 - inconclusive : otherwise, including when c1's CI includes 0 (the ratio is then unstable)
Secondary (reported with CI, no verdict weight): M1 with tenure x strong_inherited (q_{s-1} in the top third of the
sample) - does the year-1 cost grow when the inherited defense was strong? Also c1, c2 with CIs; the same with dropback
defense quality; results without windows touching 2020. Association only.
