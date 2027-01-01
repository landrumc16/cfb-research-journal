# Preregistration: C-20270101T0808Z-Q-064 (committed and pushed before any share is computed)

Question: what share of 2026 FBS-vs-FBS regular-season games ended within one score (8 points or fewer), and within
3 points, compared with each regular season 2016-2024, restricting every season to weeks 1-14?

Data: research/v8/team-games/{2016..2024,2026}.json.gz, regular season, FBS vs FBS, weeks 1-14, one row per game
(home row, or the alphabetically first team at neutral sites). 2025 never opened; postseason excluded.
Primary: share of games with |final margin| <= 8.
Uncertainty for 2026: game bootstrap, 2,000 reps, seed 20270101.
Verdict (H: 2026 had more one-score games): supported if the 2026 CI lower bound exceeds the 2016-2024 maximum;
contradicted if the 2026 point estimate is at or below the 2016-2024 maximum; inconclusive otherwise.
Secondary (descriptive): share with |margin| <= 3; because one-score frequency depends on scoring levels, the share
with |margin| <= 8 x (season points per team-game / 2016-2024 mean points per team-game), i.e. a threshold scaled to
each season's scoring; games decided in overtime are not separately identified here.
