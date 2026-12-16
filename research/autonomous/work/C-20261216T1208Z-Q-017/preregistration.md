# C-20261216T1208Z-Q-017 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question (Q-017): do programs whose recruited-talent rank exceeds their on-field efficiency rank close the gap the
following season, and do programs that outperform their talent keep doing so?

Data (retained only; no web, no CFBD). Talent: research/v6/foundation.json.gz recruiting classes (publisher snapshots,
not corroborated player facts), four-class talent for season s = player-weighted mean publisher grade of classes
s-3..s (all four classes required), so talent exists from 2019. Efficiency: research/v8/team-games, regular season,
FBS vs FBS, has_plays, >= 30 rush+dropback; per season an additive OLS of game success rate = league + offense_team -
defense_opp, giving opponent-adjusted offense and defense; net efficiency = offense - defense effect. Both converted to
within-season percentiles over FBS team-seasons with both measures.
Pairs s -> s+1: 2019->20, 2020->21, 2021->22, 2022->23, 2023->24. 2025 is never loaded (R-2025-W6-14), so 2024->25 and
2025->26 do not exist; postseason excluded (R-POST). 2020 is the shortened season (foundation limitation); a
sensitivity without pairs touching 2020 is descriptive.

Models (team-season pairs; team-clustered bootstrap, 2,000 reps, seed 20261216):
 P1 (closing the gap): eff_{s+1} = a + b * eff_s + c * talent_s. c > 0 means efficiency moves toward talent beyond
   ordinary regression to the mean, i.e. under-achievers close part of the gap and over-achievers give some back.
 P2 (over-achievement persistence): r_s = eff_s - g_s(talent_s), with g_s an OLS line fitted within season s; same for
   r_{s+1} with talent_{s+1}. Piecewise slope of r_{s+1} on r_s, separately for r_s > 0 (over-achievers, rho_over) and
   r_s <= 0 (under-achievers, rho_under).
Decision rule for H ("under-achievers close the gap, and over-achievement partly persists"):
 - supported    : c CI lower bound > 0 and rho_over CI lower bound > 0
 - mixed        : exactly one of those two holds
 - contradicted : c CI upper bound <= 0 and rho_over CI upper bound <= 0
 - inconclusive : otherwise
Descriptive: rho_over - rho_under with CI; share of programs with gap >= 20 percentile points (talent above efficiency)
whose gap shrank by at least half the next season, and the same for gap <= -20; the split by unchanged vs changed head
coach (foundation coaching flags); results without pairs touching 2020. Association only; nothing here separates
coaching from development causally.
