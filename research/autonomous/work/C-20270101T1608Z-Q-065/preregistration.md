# Preregistration: C-20270101T1608Z-Q-065 (desk A, 2027-01-01; committed and pushed before any correlation is computed)

**Question.** Were early-season FBS results less informative about later strength in 2026 than in 2016-2024?
FBS-vs-FBS regular season. 2025 is never loaded. League level only; no team names written.

**Data.** games() and ridge() imported from C-20261223T1608Z-Q-025-S1/replay.py (code, not output).

**Per season.**
- Early set: games in weeks 1-4. Late set: games in weeks 10-14.
- Teams kept: at least 2 FBS games in each set.
- Early measures: (a) unadjusted mean margin per game (home edge not removed); (b) ridge rating fitted on early games only
  (penalty 1.0, no prior, home edge fitted).
- Late measure: ridge rating fitted on late games only (penalty 1.0, no prior, home edge fitted).
- Primary statistic: Pearson correlation across kept teams between (b) and the late rating.
- Interval for 2026: bootstrap of kept teams (correlation of resampled pairs; ratings fixed), 2,000 reps, seed 20270101.

**Rule** (H: early results were less informative in 2026).
- Supported if the 2026 CI upper bound is below the 2016-2024 minimum.
- Contradicted if the 2026 point estimate is at or above the 2016-2024 minimum.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- Correlation of (a) with the late rating.
- Penalty 3.0 for both fits.
- Numbers of kept teams and early cross-team games.

**Limits.** No web, no CFBD, no reserved samples.
