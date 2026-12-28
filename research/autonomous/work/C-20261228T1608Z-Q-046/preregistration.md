# Preregistration: C-20261228T1608Z-Q-046 (committed and pushed before any correlation is computed)

Question: was FBS team form less stable within the 2026 regular season than in 2016-2024? Across teams, how strongly
did strength in weeks 1-7 correlate with strength in weeks 8-14 (FBS-vs-FBS games)?

Data: games() and ridge() from research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py (reused; one row per
FBS-vs-FBS regular-season game, home edge fitted). Seasons 2016-2024 and 2026; 2025 never loaded; postseason
excluded. Teams with at least 3 FBS-vs-FBS games in each half are kept.
Primary: within each half, ridge ratings with penalty 1.0 (halves have about 5-6 games per team); r = Pearson
correlation across teams of first-half and second-half ratings.
Uncertainty for 2026: team bootstrap of the (first, second) rating pairs, 2,000 reps, seed 20261228.
Verdict (H: 2026 form was less stable): supported if the 2026 95% CI upper bound is below the 2016-2024 minimum r;
contradicted if the 2026 point estimate lies inside the 2016-2024 range; inconclusive otherwise.
Secondary (descriptive): the same with raw margin per game (schedule-unadjusted); ratings with penalty 0.01; number of
teams per season.
