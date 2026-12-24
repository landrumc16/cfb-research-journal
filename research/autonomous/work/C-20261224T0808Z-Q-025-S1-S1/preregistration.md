# Preregistration: C-20261224T0808Z-Q-025-S1-S1 (committed and pushed before any result is computed)

Question: in the C-20261223T1608Z-Q-025-S1 replay (independent; NOT the production model), does the early-season
advantage of a preseason prior (raw weeks 1-4 Brier 0.179 vs weeks 5-14 0.185, 2016-2024) survive a difficulty
adjustment?

Existing adjustment: the review of Q-025-S1 compared each period's Brier with a same-season hindsight benchmark
(excess +0.0072 early minus late, CI -0.0020 to +0.0161). This cycle uses the other route named in the question:
restricting to competitive games, so the comparison is made on games of similar difficulty in both periods.

Replay: unchanged (replay.py functions reused: ridge ratings, prior 0.6 x previous final, penalty 3, p = Phi(m/16)),
2016-2024 regular-season FBS vs FBS; 2025 never loaded; 2026 not used here (no prior).
Difficulty measure (primary): hindsight margin = home edge + rating difference from a ridge fit (penalty 1.0) on the
whole regular season. It defines strata only; it never feeds a prediction.
Primary: games with |hindsight margin| < 14. dB = Brier(weeks 1-4) - Brier(weeks 5-14) on those games;
(season, week) block bootstrap, 2,000 reps, seed 20261224.
Verdict (H: the early advantage survives): supported if dB's CI is entirely below 0; contradicted if entirely above 0;
inconclusive otherwise.
Secondary (descriptive): dB in hindsight |margin| bands 0-7, 7-14, 14-21, 21+; the share of early vs late games in each
band; the literal variant restricting by the replay's own |predicted margin| < 14; calibration slope on the primary
subset.
