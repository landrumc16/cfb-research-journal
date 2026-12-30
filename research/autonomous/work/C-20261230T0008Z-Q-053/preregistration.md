# Preregistration: C-20261230T0008Z-Q-053 (committed and pushed before any residual is computed)

Question: is the late-season underperformance of teams with six or more wins after week 9 explained by regression
toward the mean of their weeks 1-9 results?

Data and labels: games(), ridge() from C-20261223T1608Z-Q-025-S1/replay.py and status() from
C-20261229T0808Z-Q-049-S1/late_departure.py (reused; 'eligible' = six or more wins after week 9, a simplified label).
FBS-vs-FBS regular-season games, 2016-2024 and 2026; 2025 never loaded; postseason excluded.
Ratings: weeks 1-9 ridge ratings with penalty 0.01 (near unshrunk) and fitted home edge h.
Reliability: per season, fit the same model separately on odd-numbered and even-numbered weeks among weeks 1-9;
r_half = correlation across teams rated in both; reliability rel = 2 r_half / (1 + r_half) (Spearman-Brown).
Regressed prediction for a weeks 10-14 game: h x home + rel x (r_home - r_away). Raw prediction: h x home +
(r_home - r_away).
Quantity: for eligible teams, the mean signed residual from their side in weeks 10-14 games (actual minus
prediction), pooled over 2016-2024, under raw (E_raw) and regressed (E_reg) predictions. Team-season cluster bootstrap,
2,000 reps, seed 20261230.
Verdict (H: regression to the mean explains the underperformance): supported if E_raw's CI is entirely below 0 and
E_reg's CI includes 0; contradicted if E_reg's CI is entirely below 0; inconclusive otherwise.
Secondary (descriptive): rel per season; 2026 values of E_raw and E_reg; the same for the other status groups.
