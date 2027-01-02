# Preregistration: C-20270102T2007Z-Q-073 (desk B, 2027-01-02; committed and pushed before any tier split is computed)

**Question.** Was the large 2026 early-to-late rating movement (weeks 1-4 vs weeks 10-14) concentrated in a tier of
teams? FBS-vs-FBS regular season, 2016-2024 and 2026. 2025 is never loaded. League level only; no team names.

**Known before this cycle.**
- C-20270102T1207Z-Q-071 (reviewed, qualified by desk A): the 2026 changes were broad, not driven by a few teams.
- In Q-071, 40% of teams moved by more than 1 SD, the highest share; mean d^2 was 1.238, the largest.
- Desk A noted that the changes are near-normal in every season, and that the count follows from the correlation.
- C-20270101T1608Z-Q-065: the early-to-late correlation was 0.377 in 2026.
- No tier split has been done.

**Method.** Same fits and d as C-20270102T1207Z-Q-071:
- Reuse the fitting code of C-20270101T1608Z-Q-065/early_info.py.
- Ridge fits on weeks 1-4 and on weeks 10-14, penalty 1.0, home edge fitted.
- Keep teams with at least 2 games in each window.
- Standardise ratings within each season; d = z_late - z_early.

Tiers are thirds of the kept teams by weeks 1-4 rating (top, middle, bottom). Where the count does not divide by three,
the extra teams go to the middle tier.

**Primary.** C = the largest tier's share of sum(d^2); 1/3 means even. Report which tier it is.

**Rule.** H: the 2026 movement was concentrated in one tier.
- Supported if 2026 C exceeds the 2016-2024 maximum.
- Contradicted if 2026 C is at or below the 2016-2024 median.
- Inconclusive otherwise.

**Descriptive.**
- Mean |d| by tier, with the 2026 rank per tier among ten seasons.
- Mean signed d by tier; negative for the top tier means regression toward the middle.
- Team-bootstrap CI for 2026 C (2,000 reps, seed 20270102).

**Limits.** No web, no CFBD, no reserved samples.
