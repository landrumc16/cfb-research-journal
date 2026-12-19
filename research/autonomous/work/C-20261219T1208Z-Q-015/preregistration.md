# C-20261219T1208Z-Q-015 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question (Q-015): is red-zone touchdown rate (touchdowns per red-zone trip) stable within and across seasons for
offenses and defenses, or does it regress to the mean faster than overall efficiency?

Data. research/v8/team-games, regular season, FBS vs FBS, has_plays, >= 30 rush + dropback. Seasons 2016-2024 and 2026;
2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). The red-zone definition is the data's own (rz_trips,
rz_td). Ledger disclosure: these seasons were used by earlier cycles; C-20261215T2010Z-Q-018 used red-zone TD-rate gaps
to explain 2026 forecast misses; none tested red-zone persistence.

Halves. Each team-season's eligible games sorted by date; first floor(n/2) games = half A, the rest = half B; both
halves need >= 4 games and >= 5 red-zone trips. Per half: red-zone TD rate = sum rz_td / sum rz_trips; overall
efficiency = success rate = sum succ / sum plays. Offense primary; defense (opponents' rows) secondary, same test.

Primary statistic (offense): Delta = r_SR - r_RZ, where r_X is the Pearson correlation of a team's half-A and half-B
values of X, pooled over team-seasons. Team-season bootstrap, 2,000 reps, seed 20261219.
Decision rule (H: "red-zone TD rate regresses to the mean faster than overall efficiency"):
 - supported    : Delta CI lower bound > 0 (red-zone rate less stable than success rate)
 - contradicted : Delta CI upper bound < 0 (red-zone rate more stable)
 - inconclusive : otherwise
Descriptive: r_RZ and r_SR with CIs; the same for defense; share of red-zone rate variance that binomial noise on the
observed trips explains; season-to-season r of full-season red-zone rate and success rate (2016->17 ... 2023->24; no
2024->2026 pair); split-half r of red-zone rate residualised on success rate (red-zone finishing beyond efficiency).
Association only.
