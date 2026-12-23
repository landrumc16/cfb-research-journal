# Preregistration: C-20261223T1608Z-Q-025-S1 (committed and pushed before any probability is computed)

Question: in an independent season-to-date margin-rating replay built from retained team-games, how much worse are
weeks 1-4 win probabilities than weeks 5-14, in Brier score and calibration slope? This is a labelled proxy, NOT the
production model; it says nothing directly about the production model's early-season accuracy.

Data: research/v8/team-games/{2016..2024,2026}.json.gz, regular season only (R-POST), FBS vs FBS games only, one row
per game (home row, or for neutral sites the row whose team name sorts first). 2015 FBS vs FBS regular-season games
from data/knowledge/acquired/games-2015.json supply the 2016 prior only. 2025 is never loaded (R-2025-W6-14 and the
2026-12-19 ruling), so 2026 has no prior.

Replay (fixed in advance; nothing tuned on results):
- Season s final rating: ridge least squares of margin = h*home + r_home - r_away over all of season s's regular-season
  FBS games, penalty 1.0 toward 0; h unpenalised (0 for neutral sites).
- Prior for season s: 0.6 x final rating of s-1 (0 for a team without one; all 0 in 2026).
- Prediction for a week-w game: ridge fit on that season's games in weeks < w, penalty 3.0 toward each team's prior
  (about three games' weight), h unpenalised (week 1 uses the prior and h = 2.5 fixed). Predicted home margin
  m = h*home + r_home - r_away; win probability p = Phi(m / 16).
Evaluation periods: weeks 1-4 and weeks 5-14 (week 15+ excluded). Primary sample: 2016-2024 (prior available).
Quantities: Brier score per period; difference dB = B(1-4) - B(5-14); calibration slope from a logistic regression of
the home-win outcome on logit(p) per period (1 = calibrated, < 1 overconfident).
Uncertainty: bootstrap over (season, week) blocks within each period, 2,000 reps, seed 20261223, 95% percentile CI.
Verdict (H: weeks 1-4 are worse): supported if dB's CI is entirely above 0; contradicted if entirely below 0;
inconclusive otherwise.
Secondary (descriptive, no verdict): the same for 2026 alone (no prior); per-week Brier; Brier of a constant 0.5 and
the Brier skill score per period, because early-season schedules may contain more lopsided games.
