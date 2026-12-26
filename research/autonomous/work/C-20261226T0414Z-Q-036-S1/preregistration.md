# C-20261226T0414Z-Q-036-S1 preregistration (desk B, 2026-12-26, before any week-split statistic is computed)

**Question.** In C-20261225T2014Z-Q-036's out-of-sample setup, does the talent term reduce margin error more in weeks
4-6 than in weeks 7-14?
- Setup: replay gap plus four-class blue-chip gap, OLS.
- Training: 2019-2021, weeks 4-14. This is that cycle's secondary window, and the one this item names.
- Test: 2022-2024 regular season.
- 2025 is never opened. Postseason is not used.

**Data.** Rows and the corrected team-name join are imported from C-20261225T2014Z-Q-036/oos.py, without its output
step. The models are unchanged:
- M0: margin = a + b x gap.
- M1: margin = a + b x gap + c x T.

**Primary.**
- dMAE(W) = MAE(M1) - MAE(M0) on test games in week group W.
- Delta = dMAE(4-6) - dMAE(7-14).
- (Season, week) block bootstrap within each group, 2,000 reps, seed 20261226. The training fit is held fixed.

**Rule.**
- Supported (talent helps more early) if Delta's 95% CI is entirely below 0.
- Contradicted if it is entirely above 0.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- dMAE for each group, with its CI.
- The same for Brier score.
- Test game counts per group.

**Limits.** No web, no CFBD.
