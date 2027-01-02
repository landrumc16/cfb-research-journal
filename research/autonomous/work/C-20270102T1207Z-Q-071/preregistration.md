# Preregistration: C-20270102T1207Z-Q-071 (desk B, 2027-01-02; committed and pushed before any change distribution is computed)

**Question.** Was the 2026 gap between early (weeks 1-4) and late (weeks 10-14) ratings driven by a few teams with
large changes or by many small ones? FBS-vs-FBS regular season, 2016-2024 and 2026. 2025 is never loaded. League level
only; no team names written.

**Known before this cycle.** C-20270101T1608Z-Q-065 (reviewed, qualified): the weeks 1-4 vs weeks 10-14 rating
correlation was 0.377 in 2026, lowest of ten seasons (0.42-0.58), within sampling noise, and ordinary against weeks 5-14.
The shape of the rating changes has not been examined.

**Method.** Reuse the fitting code of C-20270101T1608Z-Q-065/early_info.py (games() and ridge() from
C-20261223T1608Z-Q-025-S1/replay.py): separate no-prior ridge fits on weeks 1-4 and on weeks 10-14 (penalty 1.0, home
edge fitted); teams with at least 2 FBS games in each window. Within each season, standardise early and late ratings
to z-scores across kept teams; change d = z_late - z_early.

**Primary measure.** T10 = share of sum(d^2) held by the top 10% of teams by |d| (ceil(0.1 n) teams). It is scale-free:
a larger T10 means the change is concentrated in fewer teams.

**Rule.** H: the 2026 gap was driven by a few large movers.
- Supported if 2026 T10 exceeds the 2016-2024 maximum.
- Contradicted if 2026 T10 is at or below the 2016-2024 median.
- Inconclusive otherwise.

**Descriptive.**
- Bootstrap CI for 2026 T10 (teams resampled, 2,000 reps, seed 20270102).
- Excess kurtosis of d.
- Mean d^2 (equal to 2(1 - r)).
- Count of teams with |d| > 1 and with |d| > 2.
- T10 with 2020 excluded from the reference.

**Limits.** No web, no CFBD, no reserved samples.
