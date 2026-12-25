# C-20261225T1220Z-Q-029-S1-S1 preregistration (desk B, 2026-12-25, before any residual is computed)

**Question.** Do the production model's archived pregame forecasts understate power-conference teams against Group of
Five opponents? The item names 2017-2024 regular season. The item's own stop rule applies: stop if per-game production
forecasts are not retained.

**Retained forecasts found (inventory, no outcomes examined).**
- data/pregame-2026-history.json holds 2026 per-game forecasts (home_margin, home_win_probability; model_id
  workbook_2026_baseline), weeks 9-15 only, all divisions.
- research/v6/research-paired-predictions.json.gz holds probabilities for 2022-2024 (and 2025). Its own protocol
  labels them an exploratory chronological replay, "not authentic historical live forecasts". They are not production
  forecasts.
- No per-game production forecasts for 2017-2024 were found under data/ or research/.

**Rule.**
1. The 2017-2024 question is unanswerable from retained data. That part is suspended.
2. Partial check on 2026:
   - Count 2026 power-vs-Group-of-Five cross-conference FBS regular-season games with an archived forecast. Group of
     Five means AAC, C-USA, MAC, MW or Sun Belt. Power flags come from the 2026 challenger-feature records; conferences
     from team-games 2026.
   - If at least 30 games, compute the power-side mean residual (margin minus forecast margin) with a game bootstrap
     (2,000 reps, seed 20261225), and give a verdict on that partial question: supported if the CI is above 0,
     contradicted if below 0, inconclusive otherwise.
   - If fewer than 30, report the count only and suspend.

**Reserved samples.** research-paired-predictions is read with 2025 rows dropped on read. During the inventory this
cycle the file was parsed once with its 2025 rows in memory. Only a row count per season and one 2022 record were
printed; no 2025 value was examined or used. This is disclosed in ESCALATIONS.md for owner confirmation.

**Limits.** No web, no CFBD.
