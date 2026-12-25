# C-20261225T2014Z-Q-036 preregistration (desk B, 2026-12-25, before any out-of-sample statistic is computed)

**Question.** Does adding the four-class blue-chip share difference to the v8 replay gap reduce out-of-sample margin
error on later regular seasons? The work is kept separate from the production engine.

**Deviation from the queued wording, stated in advance.**
- The four-class talent measure needs recruiting classes s-3..s. The foundation starts in 2016, so the measure exists
  only from 2019. Training on 2017-2020 is therefore impossible.
- Primary training window: 2019-2020. Secondary: 2019-2021.
- Test window: 2022-2024, weeks 4-14, as queued.
- 2025 is never opened. Postseason is not used.

**Data.**
- Gap rows, team names and the talent function are taken from C-20261225T0808Z-Q-034-S1/talent_gap.py, imported
  without its output step. That file's rows are built from C-20261224T1608Z-Q-033's matched gap records.
- The name join is corrected as in the desk B review of that cycle: App State, Miami, UL Monroe and Sam Houston are
  mapped to the foundation's names.
- T = home blue4 - away blue4, in percentage points. Games without T on either side are excluded from both models, so
  the comparison runs on identical games.

**Models, fitted by OLS on training weeks 4-14.**
- M0: margin = a + b x gap.
- M1: margin = a + b x gap + c x T.

**Primary.** On test games, dMAE = MAE(M1) - MAE(M0). Bootstrap over (season, week) blocks of test games, 2,000 reps,
seed 20261225. The training fit is held fixed, because this is the out-of-sample comparison.

**Rule.**
- Supported (talent improves out-of-sample margins) if the 95% CI of dMAE is entirely below 0.
- Contradicted if it is entirely above 0.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- (a) Brier difference with p = Phi(prediction / s), where s is the training residual SD of each model.
- (b) dMAE and dBrier with training on 2019-2021.
- (c) The fitted c.
- (d) Test dMAE within power vs non-power cross-conference games.

**Limits.** No web, no CFBD.
