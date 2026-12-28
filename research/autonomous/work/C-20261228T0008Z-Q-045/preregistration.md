# Preregistration: C-20261228T0008Z-Q-045 (committed and pushed before any season value is computed)

Question: what share of 2026 FBS teams' scoring margin per game is accounted for by field-goal points over expectation
plus net return-TD points, and how does the 2026 spread of those values compare with 2016-2024? League level only; no
team rankings are published.

Data: ST(team, season) = fg_poe + ret_td per game from C-20261224T1225Z-Q-032's season() (reused; D4
regular-season-only special-teams counts; game counts over all regular-season games of the FBS team). Margin per game
M(team, season) = mean (pf - pa) over the same regular-season games (research/v8/team-games, team_fbs rows). Seasons
2016-2024 and 2026; 2025 never opened; postseason excluded.
Per season: SD of ST across teams; accounting share A = cov(ST, M) / var(M) (the share of the cross-team variance in
margin that special-teams points carry, counting their covariance with everything else).
Uncertainty for 2026: team bootstrap, 2,000 reps, seed 20261228.
Verdict (H: special teams carried a different share of margin in 2026): supported if the 2026 95% CI of A lies entirely
outside the 2016-2024 range of A; contradicted if the 2026 point estimate of A is inside that range; inconclusive
otherwise.
Secondary (descriptive): SD of ST and its two components per season; SD of margin per game per season.
