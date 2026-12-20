# C-20261220T1208Z-Q-017-S1 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question: does next-season efficiency move toward talent because of the arriving class (talent_{s+1} - talent_s) or
toward the returning roster's talent? Extends C-20261216T1208Z-Q-017 (upheld), whose pairs have been seen: there,
eff_{s+1} rose 0.386 percentile points per talent percentile (CI 0.312 to 0.468), holding eff_s.

Data (as C-20261216T1208Z-Q-017, its own builders): 601 FBS team-season pairs 2019->20 ... 2023->24; four-class talent
percentile (player-weighted mean publisher grade, classes s-3..s) and opponent-adjusted net success-rate percentile, both
within season. 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). Added variables:
 - d_tal = talent percentile in s+1 minus in s (arriving class and departures in four-class terms);
 - ret = research/v6/foundation.json.gz roster.retained_share_of_prior_roster for season s+1 (observed roster membership,
   not playing time; pairs without it are dropped from all models so every model uses the same rows).
Models on the same rows (OLS, team-clustered bootstrap, 2,000 reps, seed 20261220):
 - M0: eff_{s+1} ~ eff_s + tal_s                      (c0 = coefficient on tal_s; replicates Q-017 on these rows)
 - M1: eff_{s+1} ~ eff_s + tal_s + d_tal + ret        (c1 = coefficient on tal_s)
 Share explained by arrivals and retention: A = 1 - c1 / c0.
Decision rule (H: "movement toward talent comes mainly from the arriving class, not the returning roster"):
 - supported    : d_tal coefficient CI lower bound > 0 AND A CI lower bound > 0.5
 - contradicted : A CI upper bound < 0.5 (most of the movement stays with the season-s talent level)
 - inconclusive : otherwise
Descriptive: coefficients and CIs of d_tal and ret; M1 without 2020-touching pairs; same-coach vs changed-coach subsets.
Association only: transfers are not in four-class talent; nothing here separates development from coaching.
