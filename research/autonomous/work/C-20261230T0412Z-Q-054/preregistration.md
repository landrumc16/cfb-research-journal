# C-20261230T0412Z-Q-054 preregistration (desk B, 2026-12-30, before any comparison is computed)

**Question.** In one like-for-like setup, how does the out-of-sample gain from the blue-chip gap compare between frozen
weeks 1-7 ridge ratings and weekly-updated season-to-date ridge ratings?
- Same games.
- Training 2019-2021; test 2022-2024.
- Weeks 8-14, regular season.
- 2025 is never loaded.

**Data.** games(), ridge() and blue4() are imported from C-20261229T2012Z-Q-052/late_talent.py's sources, without
their outputs. A game enters only if both bases rate both teams and both blue-chip values exist.
- Frozen base m0f: ridge (penalty 1.0, home fitted) on weeks 1-7.
- Weekly base m0w: ridge (penalty 1.0) on all games before the game's week, with the home edge fitted, or fixed at 2.5
  if no past game exists.

**Models, for each base m (OLS on training games).**
- M0(m): margin = a + b x m.
- M1(m): margin = a + b x m + c x T, where T is the blue-chip gap.
- gain(m) = MAE(M1) - MAE(M0) on test games.

**Primary.**
- Delta = gain(frozen) - gain(weekly).
- Joint bootstrap: resample (season, week) blocks of both training and test games and refit each rep. 2,000 reps,
  seed 20261230.

**Rule.**
- Supported (talent adds more to frozen ratings) if Delta's 95% CI is entirely below 0.
- Contradicted if it is entirely above 0.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- gain(weekly) with its CI, on whether talent helps weekly ratings at all in weeks 8-14.
- MAE of each base.

**Limits.** No web, no CFBD.
