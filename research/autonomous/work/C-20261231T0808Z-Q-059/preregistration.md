# Preregistration: C-20261231T0808Z-Q-059 (committed and pushed before any gap is computed)

Question: were 2026 FBS non-conference games between teams of more unequal strength than in 2016-2024?

Data: games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py (reused; FBS-vs-FBS regular-season games, home
edge fitted). Non-conference: the two teams' team_conf differ, or either is FBS Independents (team-games labels).
Seasons 2016-2024 and 2026; 2025 never loaded; postseason excluded. League level only; no team names written.
Ratings: full-season ridge, penalty 1.0 (primary); 0.01 and 3.0 (secondary, because earlier reviews found spread
measures sensitive to the penalty).
Primary: mean absolute rating gap |r_home - r_away| over non-conference games.
Uncertainty for 2026: game bootstrap of the non-conference gaps (ratings fixed), 2,000 reps, seed 20261231.
Verdict (H: 2026 non-conference games were more unequal): supported if the 2026 CI lower bound exceeds the 2016-2024
maximum at penalty 1.0 and the 2026 point estimate is the highest at all three penalties; contradicted if the 2026
point estimate is at or below the 2016-2024 maximum at penalty 1.0; inconclusive otherwise.
Secondary (descriptive): the same gap for conference games; the across-team correlation between a team's rating and
its non-conference opponents' mean rating (teams with 2+ non-conference FBS games); non-conference game counts.
