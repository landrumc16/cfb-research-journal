# Preregistration: C-20261228T0808Z-Q-045-S1 (committed and pushed before any rating spread is computed)

Question: was the 2026 FBS spread of margin per game (SD 9.71, the smallest of 2016-2024 and 2026;
C-20261228T0008Z-Q-045) matched by a smaller spread of team strength, or only by lower scoring?

Method: per regular season (2016-2024, 2026), ridge ratings on FBS-vs-FBS games with games() and ridge() from
C-20261223T1608Z-Q-025-S1/replay.py (reused), rating penalty 0.01 (near-unpenalised; the reviews of Q-043-S1 showed
heavier penalties distort level estimates), home edge fitted. Strength spread = SD of team ratings. 2025 never loaded;
postseason excluded. Uncertainty for 2026: game bootstrap refitting ratings, 2,000 reps, seed 20261228.
Verdict (H: 2026 teams were more evenly matched in strength): supported if the 2026 95% CI of the rating SD lies
entirely below the 2016-2024 minimum; contradicted if the 2026 point estimate lies inside the 2016-2024 range;
inconclusive otherwise.
Secondary (descriptive): rating SD divided by league points per FBS-vs-FBS team-game (relative spread); the same at
penalty 1.0; the residual SD of the rating fit per season.
