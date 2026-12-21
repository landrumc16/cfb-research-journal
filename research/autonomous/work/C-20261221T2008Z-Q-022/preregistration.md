# C-20261221T2008Z-Q-022 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question (Q-022): does quarterback continuity (returning passing production) change how a team's passing offense
performs against strong pass defenses early in a season, compared with later in the season?

Prior (internal, context only): C-20261221T0408Z-Q-002-S1 found the retained percentPassingPPA has extreme ratio values
(167 of 940 outside 0-100%); here it is clipped to [0, 1] before use, decided in advance.

Data. research/v8/team-games, regular season, FBS vs FBS, has_plays, >= 30 rush + dropback, db >= 10. Seasons 2017-2024
(returning-YYYY.json exists 2017-2024; 2026 has no returning file; 2025 never loaded, R-2025-W6-14). Postseason excluded
(R-POST).
Per offense-game: dropback success rate (db_succ / db). Leave-one-out season profiles (excluding the game itself):
offense dropback SR, opponent's dropback SR allowed, league mean; expected = offense + opponent allowed - league.
Residual = game dropback SR - expected.
Groups (within season): continuity = clipped percentPassingPPA; LOW = bottom tercile, HIGH = top tercile. Strong pass
defense = opponent's leave-one-out dropback SR allowed in the best (lowest) tercile; OTHER = the rest. EARLY = weeks
1-5, LATE = weeks 6 and later.
Statistic: T = [mean resid(LOW, strong, EARLY) - mean resid(LOW, strong, LATE)]
              - [mean resid(HIGH, strong, EARLY) - mean resid(HIGH, strong, LATE)]
 predicted < 0 (low-continuity passing offenses underperform more against strong pass defenses early, relative to late,
 than high-continuity offenses). Team-season clustered bootstrap (offense team-seasons), 2,000 reps, seed 20261221.
Decision rule (threshold 0.02 dropback success rate):
 - supported    : T CI upper bound < 0 and T <= -0.02
 - mixed        : T CI upper bound < 0 and T > -0.02
 - contradicted : T CI inside (-0.02, +0.02)
 - inconclusive : otherwise
Descriptive: the four cell means per group; the same T against OTHER defenses (a placebo); T on overall success rate.
Association only; continuity is returning passing PPA share, not whether the starting quarterback returned.
