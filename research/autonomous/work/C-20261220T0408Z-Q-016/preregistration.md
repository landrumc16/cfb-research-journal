# C-20261220T0408Z-Q-016 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question (Q-016): is a team's late-game success-rate change relative to its earlier play (in-game adjustment) a stable
staff trait across seasons under the same head coach, or noise?

Definitions (production source src/cfb_analytics/v8_sources.py, read before analysis): late_plays / late_succ count
offensive plays in the 4th quarter or overtime with the score within 8 points (CLOSE_LATE_MARGIN = 8); plays / succ
exclude garbage time. "Finish" for a set of games = late_succ / late_plays - succ / plays (close-late success rate minus
overall success rate).

Prior work and sample status (internal, context only): the 2026-12-13 coaching preregistration's C2 tested season-to-
season "finishing" persistence at program level (development pairs 2016->17..2019->20, validation 2021->22..2024->25):
slopes 0.019 (CI -0.106 to 0.135) and 0.006 (CI -0.084 to 0.101), inconclusive; research/v10/SAMPLE-LEDGER.md marks
those program-seasons as used for program-persistence questions. A season-to-season same-coach test on them cannot be
independent confirmation, so it is descriptive only here. The primary test is new: WITHIN-season persistence, where the
staff is the same by construction.

Data. research/v8/team-games, regular season, FBS vs FBS, has_plays, >= 30 rush + dropback. Seasons 2016-2024 and 2026;
2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). Same-coach flags: research/v6/foundation.json.gz
(unambiguous dominant coach; same as prior season).

Primary (within season, offense): each team-season's eligible games sorted by date, split into first floor(n/2) and the
rest; both halves need >= 4 games and >= 15 late plays. Finish computed per half. Statistic: Pearson r of half-A and
half-B finish pooled over team-seasons; team-season bootstrap 2,000 reps, seed 20261220.
Decision rule (H: "finish is a stable staff trait"):
 - supported    : r >= 0.20 and CI lower bound > 0
 - mixed        : CI lower bound > 0 and r < 0.20
 - contradicted : CI upper bound < 0.20
 - inconclusive : otherwise
Descriptive (no verdict weight): binomial-noise share of half-season finish variance (late-play component); defense
(opponents' rows); season-to-season r of full-season finish (>= 30 late plays per season) for pairs with the same
unambiguous head coach vs a changed coach (2016->17 ... 2023->24; not independent of C2). Association only; "in-game
adjustment" is not observed directly.
