# Q-012 preregistration (committed and pushed before any result is computed)

Question: which matters more for who wins a game, the success-rate gap or the explosive-play-rate gap between the two
teams, and does the answer differ for favorites and underdogs?

Prior work, context only (internal, not evidence): research/v10/studies/R2.json and R3.json used PREGAME season
profiles (explosive measure adds pregame value; "underdog more explosive" marks upsets). This study uses the IN-GAME
gaps, which no prior study or cycle tested against the winner.

## Data (retained only; no web, no CFBD)

research/v8/team-games, regular season, FBS vs FBS, both rows with plays and >= 30 rush+dropback each. Seasons
2016-2024 and 2026; 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). One row per game.
In-game gaps (A minus B): SR gap = succ/plays; EX gap = expl/plays (the file's explosive-play count). Ties excluded.

## P1 (all games, perspective: home team; neutral: alphabetical first)

Logistic regression of A-wins on z(SR gap) and z(EX gap) (standardised over all games). Unique contribution of each =
increase in mean log-loss when it is removed. 2000 game bootstrap resamples, seed 20261216.
 - "SR matters more" if SR unique > EX unique in >= 95% of resamples; "EX matters more" symmetric; else "comparable".

## P2 (favorites vs underdogs)

Favorite = team with the higher pregame expected margin from season-to-date points: d = ((A ppg + B papg) -
(B ppg + A papg))/2 plus a home term of 2.5 points (A at home); both teams >= 3 prior FBS games; |expected| < 0.5
excluded (no favorite). For each game, classify the winner's in-game edges: "EX-only" = winner had the higher
explosive rate but not the higher success rate; "SR-only" the reverse.
Statistic: share of EX-only wins among underdog wins minus share among favorite wins (Delta_EX). Bootstrap CI as P1.
 - "differs" if Delta_EX >= 0.05 and its CI excludes 0 (underdogs lean more on explosiveness);
 - "differs (reverse)" if Delta_EX <= -0.05 and CI excludes 0;
 - "no material difference" if the CI lies within (-0.05, +0.05);
 - otherwise "unclear".

## Verdict for H ("success-rate gap matters more than explosive gap for who wins, and underdog wins lean more on
## explosiveness than favorite wins")

 - supported    : P1 = SR more AND P2 = differs
 - contradicted : P1 = EX more, OR (P1 = SR more AND P2 = no material difference or differs (reverse))
 - mixed        : P1 = SR more and P2 unclear, or P1 comparable and P2 = differs
 - inconclusive : otherwise
Descriptive: per-season P1 uniques; SR-only shares; accuracy of "team with higher SR wins" and "higher EX wins".
In-game gaps are partly consequences of the game; nothing here is causal.
