# Preregistration: C-20270101T0008Z-Q-062 (committed and pushed before any spread is computed)

Question: did the between-conference spread of four-class blue-chip share widen from 2019-2023 to 2024 and 2026,
and does it track the between-conference spread of rating strength across seasons?

Data: four-class blue-chip share (classes s-3..s, class-size weighted) from research/v6/foundation.json.gz via blue4()
in C-20261229T1215Z-Q-050/departures.py (reused, with its team-name aliases); conference = team_conf of FBS teams in
research/v8/team-games/{s}.json.gz; FBS Independents excluded; conferences with 8+ teams with a blue4 value.
Seasons 2019-2024 and 2026 (2025 never opened; the 2026 value uses classes 2023-2026 as retained).
Per season: team-weighted SD of conference mean blue4 (percentage points).
Uncertainty for 2026 and 2024: bootstrap of teams within conferences, 2,000 reps, seed 20270101.
Verdict (H: the talent spread widened): supported if both the 2024 and 2026 point estimates exceed the 2019-2023
maximum and the 2026 CI lower bound exceeds it; contradicted if the 2026 point estimate is at or below the 2019-2023
maximum; inconclusive otherwise.
Secondary (descriptive): Pearson correlation across the seven seasons between the talent spread and the
noise-corrected rating spread at penalty 1.0 from C-20261231T1212Z-Q-057-S1/conf_spread.json; number of conferences
and teams per season. League level only; no team names written.
