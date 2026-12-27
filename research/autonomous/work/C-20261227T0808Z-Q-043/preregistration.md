# Preregistration: C-20261227T0808Z-Q-043 (committed and pushed before any home-edge estimate is computed)

Question: how large was FBS home-field advantage in each regular season 2016-2024 and 2026, by a per-season ridge
rating fit (margin = home edge + team ratings) on FBS-vs-FBS games, neutral sites coded 0?

Method: reuse games() and ridge() from research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py (one row per
FBS-vs-FBS regular-season game; hfa = 1 at a true home site, 0 at neutral sites; ridge penalty 1.0 on team ratings,
home edge unpenalised). One fit per season. 2025 never loaded (games() asserts it); postseason excluded.
Uncertainty: game bootstrap within each season (refit each rep), 2,000 reps, seed 20261227.
Verdict (H: 2026 home edge differed from 2016-2024): supported if the 2026 95% CI lies entirely outside the
2016-2024 range of point estimates; contradicted if the 2026 point estimate lies inside that range; inconclusive
otherwise.
Secondary (descriptive): 2020 (attendance restricted) against the other seasons; home win rate and mean home margin per
season (raw, not rating-adjusted); the range without 2020.
