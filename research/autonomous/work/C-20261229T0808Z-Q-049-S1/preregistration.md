# Preregistration: C-20261229T0808Z-Q-049-S1 (committed and pushed before any late-season residual is computed)

Question: did 2026 FBS teams' late-season results (weeks 10-14) depart more from their weeks 1-9 ratings than in
2016-2024, and is the departure larger for teams already out of bowl-eligibility contention or already bowl-eligible
after week 9?

Ratings: per season, ridge ratings (games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py, reused; penalty
1.0, home edge fitted) on FBS-vs-FBS regular-season games of weeks 1-9. Residual for each FBS-vs-FBS game in weeks
10-14: margin - (h x home + r_home - r_away). Teams without a weeks 1-9 rating are skipped (counted).
Primary: mean absolute residual (MAR) of weeks 10-14 games per season.
Uncertainty for 2026: week-block bootstrap (weeks resampled, ratings held fixed), 2,000 reps, seed 20261229.
Verdict (H: 2026 late results departed more): supported if the 2026 MAR CI lower bound exceeds the 2016-2024 maximum;
contradicted if the 2026 point estimate is at or below the 2016-2024 maximum; inconclusive otherwise.
Secondary (descriptive): status after week 9 from each FBS team's regular-season results to date (all opponents, wins
W, losses L) and its remaining regular-season games R in the retained schedule: eliminated (W + R < 6), eligible
(W >= 6), contending (otherwise). Per status, mean signed residual from that team's side and mean absolute residual,
per season. The six-win threshold is a simplification (FCS-win and other eligibility rules are not modelled); it is a
label for grouping, not a verified eligibility fact. 2025 never loaded; postseason excluded.
