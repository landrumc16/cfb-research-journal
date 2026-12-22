# C-20261216T0408Z-Q-013-S1 preregistration (committed and pushed before any result is computed)

Question: among the most extreme pass-heavy offenses and pass rushes (top decile of each, 2016-2024 and 2026), is there
an extra efficiency loss that C-20261216T0408Z-Q-013's tercile test would dilute?

Seen before (disclosed): Q-013's tercile result (DiD +0.0042, CI -0.0050 to +0.0130). This desk's review of Q-013 also
ran, exploratorily, a QUINTILE version (top vs bottom fifth of dropback share, top fifth of sack rate): +0.0122 (CI
-0.0012 to +0.0260), and a later-season tercile version (-0.0057, CI -0.0195 to +0.0072). The decile cells have not
been computed.

Data and residuals: exactly Q-013's sack_clash.py season_rows() (regular season, FBS vs FBS, both teams >= 3 prior
games, season-to-date profiles, success-rate residual against the additive expectation), seasons 2016-2024 and 2026;
2025 never loaded (R-2025-W6-14); postseason excluded (R-POST).
Groups, cut within each season over offense-game rows: pass-heavy = top decile of offense dropback share; run-heavy =
bottom decile; high-sack defense = top decile of defense sack rate; other = the rest.
Statistic: DiD = [resid(pass-heavy vs high-sack) - resid(pass-heavy vs other)] - [resid(run-heavy vs high-sack) -
resid(run-heavy vs other)]; predicted < 0. 2,000 game resamples (both offense rows of a game together), seed 20261222.
Decision rule (threshold 0.015 success rate, as Q-013):
 - supported    : CI upper bound < 0 and DiD <= -0.015
 - mixed        : CI upper bound < 0 and DiD > -0.015
 - contradicted : CI lower bound > -0.015
 - inconclusive : otherwise
Descriptive: cell sizes; the same on dropback success and sacks per dropback residuals; later-season games only (after
each season's median date). Association only.
