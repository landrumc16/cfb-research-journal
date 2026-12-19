# C-20261215T2010Z-Q-018-S1 preregistration (committed and pushed before any result is computed)

Question: is the turnover-margin surprise in 2026 forecast misses (C-20261215T2010Z-Q-018) predictable pregame from
season-to-date turnover and havoc rates, or does it behave as noise?

Prior work (internal, context only): Q-018 found the unanticipated turnover gap had the largest unique share of 2026
forecast-miss variance (0.163); its 259 games and their surprises have been seen. R3 (research/v10/studies) found
'underdog forces more turnovers' did not mark upsets (CI -0.007 to 0.054).

Data (retained only; no web, no CFBD): research/v8/team-games 2016-2024 and 2026 regular season, FBS vs FBS, has_plays,
>= 30 rush + dropback each; data/pregame-2026-history.json via Q-018's own load()/design() for P2. 2025 never loaded
(R-2025-W6-14); postseason excluded (R-POST).

Pregame predictors (season-to-date, earlier dates only, both teams >= 3 prior games; home = home team, neutral:
alphabetical first):
 - exp_to = ((H takeaways/g + A giveaways/g) - (A takeaways/g + H giveaways/g)) / 2
 - havoc_gap = z(H sack rate forced + H stuff rate forced) - z(A ...), z = within-season standardisation of each
   team's summed rates
Outcome: turnover margin (away turnovers - home turnovers).

P1 (all games, out of sample): residualise the turnover margin on the points baseline (d and home, as Q-011), fitted
on 2016-2021; regress the residual on exp_to and havoc_gap (fitted 2016-2021); out-of-sample R^2 on 2022-2024 and 2026
= 1 - SSE(model)/SSE(zero). 2,000 game resamples of the validation games, seed 20261219.
P2 (Q-018's 259 forecast games): Pearson r between that cycle's standardised turnover surprise and this cycle's
exp_to (2026 season-to-date before each game); 2,000 game resamples.

Verdict for H ("the turnover surprise is predictable pregame"):
 - supported    : P1 R^2 >= 0.02 with CI lower > 0, AND P2 r CI lower > 0
 - mixed        : exactly one of those holds
 - contradicted : P1 R^2 CI upper < 0.01 AND P2 r CI includes 0
 - inconclusive : otherwise
Descriptive: P1 coefficients; P2 with havoc_gap; the share of turnover-margin variance in validation games explained.
Association only.
