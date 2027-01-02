# Preregistration: C-20270102T0808Z-Q-068 (desk A, 2027-01-02; committed and pushed before any pairing or Brier is computed)

**Question.** Were 2026 same-conference FBS games between teams with no recent shared conference history harder to
forecast, and were there more of them? FBS-vs-FBS regular season, weeks 5-14. 2025 is never loaded. League level only;
no team names written.

**Familiarity.** A same-conference game (both teams share a non-independent team_conf label in research/v8/team-games)
is *familiar* if the two teams shared a conference label in any lookback season, *new* otherwise.
- Primary lookback: seasons s-2, s-3 and s-4. Because 2025 cannot be loaded, 2026 must look back to 2022-2024; using the
  same one-season gap for every season keeps the comparison even. Eligible seasons: 2020-2024 and 2026 (2016 is the
  first retained season); reference = 2021-2024 (2020 reported, excluded).
- Secondary lookback (as the queue item words it): s-1, s-2, s-3 for 2019-2024; 2022-2024 for 2026. Biased for 2026: a
  pairing that first met in conference in 2025 counts as new.

**Forecasts.** No-prior replay as in C-20270101T2007Z-Q-066/links.py (games(), ridge(), Phi from
C-20261223T1608Z-Q-025-S1/replay.py; penalty 3.0; home edge 2.5 fixed if no past games; Phi(m/16); ties dropped),
weeks 5-14.

**Measures per season.** Share of same-conference weeks 5-14 games that are new; Brier for new and for familiar games;
gap = Brier(new) - Brier(familiar). 2026 interval for the gap: game bootstrap within each group, 2,000 reps, seed 20270102.

**Rule** (H: 2026 had more new pairings and they were harder to forecast; primary lookback).
- Supported if the 2026 new share exceeds the 2021-2024 maximum AND the 2026 gap CI lower bound is above 0.
- Contradicted if the 2026 gap point estimate is at or below 0, OR the 2026 new share is at or below the 2021-2024 median.
- Inconclusive otherwise.

**Descriptive.** Same measures with the secondary lookback; numbers of new games per season; reference-season gaps.

**Limits.** No web, no CFBD, no reserved samples.
