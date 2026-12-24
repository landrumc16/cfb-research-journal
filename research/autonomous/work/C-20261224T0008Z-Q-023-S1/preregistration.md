# Preregistration: C-20261224T0008Z-Q-023-S1 (committed and pushed before any model is fitted)

Question (partial): how much of season scoring margin do field-goal efficiency by distance and return touchdowns explain
beyond offensive and defensive efficiency? Field position cannot be included (not retained; C-20261222T2008Z-Q-018-S2).

Why now and why 2026 only: data/knowledge/acquired/special_teams_plays-2026.json (sha256 d610c812...4e27) is the first
retained special-teams file whose scope is regular-season games only. The 2016-2024 files include bowl and CFP plays
(R-POST forbids fitting on them), and 2025 is reserved. So this is one season, 138 FBS teams.

Data: research/v8/team-games/2026.json.gz, regular season, FBS teams, all opponents. Per team, per game:
- y = (points for - points against) / games;
- offensive success rate = sum off.succ / sum off.plays; defensive success rate allowed = same from the opponent's
  row of each game (games whose opponent row is missing are counted and skipped for the defensive rate);
- turnover margin per game (opponent turnovers - own turnovers, from the same rows);
- FG points over expectation per game: 3 x sum over distance bins (under 30, 30-39, 40-49, 50+) of
  (made - attempts x league make rate in that bin), league rates from the same file; unknown-distance attempts excluded;
- net return-TD points per game: 7 x (kickoff + punt return TDs - those allowed + 0 x blocks) / games, with
  fg_block_td_allowed counted as allowed.
Models (OLS): M0 y ~ off_sr + def_sr + to_margin; M1 = M0 + fg_poe + ret_td_net.
Quantity: dR2 = R2(M1) - R2(M0); team bootstrap, 2,000 reps, seed 20261224, 95% percentile CI.
Verdict (H: special teams as measured add a meaningful share beyond efficiency): supported if the CI of dR2 lies
entirely above 0.01; contradicted if entirely below 0.01; inconclusive otherwise.
Secondary (descriptive, no verdict): each special-teams coefficient (points-accounting expectation is about 1 point of
margin per point); a punting term (gross yards per punt) added to M1; standardized coefficients.
