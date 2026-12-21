# C-20261214T0815Z-Q-004-S1 preregistration (committed and pushed before any result is computed)

Question: does adding regular-season defensive performance (points per drive allowed, opponent-adjusted) to the survival
model reduce the lasting-cohort year-4 offensive gain beyond selection?

Prior (internal, context only): C-20261214T0815Z-Q-004 (reviewed): year-4 ppd excess of lasting tenures O = +14.5, survival-
weighted null N = +4.3, gain G = +10.2 (CI 2.9 to 17.3); its preregistration listed 'defense is not modelled in selection'
as a known limitation that would make N too small.
Data check before this preregistration (no outcome computed): in team-game rows where drive_plays exceeds 1.2 x plays,
drive counts and drive points are normal (drive points equal the final score at the median), so points per drive is not
affected by the drive_plays inconsistency escalated on 2026-12-21.

Design: identical to Q-004's survivorship.py (its build(), windows, excess definition, logistic selection model, null
windows, team-cluster bootstrap with refit, 2,000 reps, seed 20261214), regular season 2016-2024 only, 2025 never
loaded (R-2025-W6-14), postseason excluded (R-POST).
Added: defensive ppd allowed, opponent-adjusted the same way portability_study adjusts offense: def_raw(t) = opponents'
drive points / drives against t; def_adj = def_raw - mean over t's opponents of their offensive raw ppd + league mean;
percentile within season with HIGHER = BETTER defense (100 - pct of def_adj). rho_def_k from all-program lag-k; defensive
excess_k defined as for offense.
Models:
 - Primary (Q-004 replication): selection on offensive ppd excess years 1-3 and win pct years 1-3 -> G_off.
 - Extended: selection on offensive ppd excess years 1-3, win pct years 1-3 and defensive ppd excess years 1-3 -> G_def.
 - Statistic: delta = G_def - G_off for ppd_adj year 4, computed within each bootstrap replicate.
Decision rule (H: "adding defense to selection reduces the year-4 offensive gain"):
 - supported    : delta CI upper bound < 0
 - contradicted : delta CI inside (-2, +2) percentile points
 - inconclusive : otherwise
Descriptive: G_def with CI; selection coefficients; years 1-3; passing and rushing. Association only.
