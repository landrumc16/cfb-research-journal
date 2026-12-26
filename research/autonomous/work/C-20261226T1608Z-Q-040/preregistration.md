# Preregistration: C-20261226T1608Z-Q-040 (committed and pushed before any season value is computed)

Question: how did the 2026 FBS regular season's league-wide scoring environment (points per game, plays per game,
points per drive, explosive-play rate) compare with each regular season 2016-2024?

Data: research/v8/team-games/{2016..2024,2026}.json.gz, regular season only, FBS vs FBS team-game rows (each game
counted from both sides). 2025 never opened; postseason excluded.
Metrics per season: points per team-game (mean pf); offensive plays per team-game (mean off.plays, rows with play
data only); points per drive (sum off.drive_pts / sum off.drives, rows with drives > 0; drive_plays, which has a
known defect, is not used); explosive-play rate (sum off.expl / sum off.plays).
Uncertainty for 2026: bootstrap over 2026 games (both rows of a game together), 2,000 reps, seed 20261226.
"Notable" (fixed now): the 2026 value lies outside the 2016-2024 range (minimum to maximum of the nine seasons).
Verdict (H: 2026 had a notably different scoring environment): supported if at least 2 of the 4 metrics are notable;
mixed if exactly 1; contradicted if none.
Secondary (descriptive): the same with 2020 excluded from the reference range; 2026 rank among the ten seasons;
weeks 1-14 coverage of 2026; rows lacking play or drive data per season.
