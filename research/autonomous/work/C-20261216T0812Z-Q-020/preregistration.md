# Q-020 preregistration (committed and pushed before any result is computed)

Question: is there an interaction beyond additive efficiency when a havoc-generating defense (high sack and run-stuff
rates) meets an offense that struggles on early downs, i.e. does the offense fall further behind schedule than both
teams' averages predict?

Deviation stated in advance: the retained team-game rows have no down split, so early-down success cannot be measured
directly. "Behind schedule" is measured by THIRD-DOWN SHARE = third-down plays / plays (an offense that fails on first
and second down reaches third down more often). An offense that "struggles on early downs" = top tercile of its
season-to-date third-down share. Early-down success itself is recorded as unknown [U].

Data. research/v8/team-games, regular season, FBS vs FBS, has_plays, each side >= 30 rush + dropback. Seasons
2016-2024 and 2026; 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). Ledger disclosure: these seasons
were used by matchup-dynamics S1-S3 and by C-20261215T1613Z-Q-011, C-20261216T0010Z-Q-012 and
C-20261216T0408Z-Q-013; none tested third-down share or havoc. New question on seen games.

Pregame profiles (season-to-date, earlier dates only; both teams >= 3 prior eligible games):
 offense: third-down share; defense: third-down share forced (opponents' third / opponents' plays), sack rate forced
 (opponent sacks / opponent dropbacks), stuff rate forced (opponent rush_stuff / opponent rushes); league third-down
 share to date.
Havoc defense = top tercile of z(sack rate forced) + z(stuff rate forced), z within season.
Outcome per offense-game: third-share residual = game third-down share - (offense share + defense share forced - league).
Groups cut within each season: struggling offense = top tercile of offense third-down share; efficient offense =
bottom tercile.

Primary: DiD = [resid(struggling vs havoc) - resid(struggling vs other)] - [resid(efficient vs havoc) -
resid(efficient vs other)]; predicted > 0. 2,000 game resamples (both offense rows together), seed 20261216.
Practical threshold 0.010 third-down share (about 0.7 extra third downs in a 70-play game).
 - supported    : CI lower > 0 and DiD >= 0.010
 - mixed        : CI lower > 0 and DiD < 0.010
 - contradicted : CI upper < 0.010
 - inconclusive : otherwise
Descriptive (no verdict weight): the same DiD on success-rate residual and on third-down conversion residual; the
primary DiD in later-season games only (after each season's median eligible date, steadier profiles, as a check on
early-season tercile noise); the DiD by era (2016-2020, 2021-2024+2026). Association only; no schematic claim.
