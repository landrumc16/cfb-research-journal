# Preregistration: C-20261231T0008Z-Q-058 (committed and pushed before any comparison is computed)

Question: in the no-prior replay, does fixing the home edge at the previous seasons' pooled full-season value
(instead of refitting it each week) reduce weeks 5-8 margin error more than weeks 9-14, 2017-2024 test seasons?

Replay: C-20261228T0412Z-Q-044/predictability.py run(s, False), patched exactly as in
C-20261230T1608Z-Q-055-S1/home_shrink.py to keep the in-season home edge h, rating difference d, site flag and margin.
For test season s (2017-2024), H0(s) = mean full-season home edge (ridge penalty 3.0, all regular-season FBS-vs-FBS
games) over all retained earlier seasons 2016..s-1. Fixed prediction: H0(s) x home + d. Original: h x home + d.
2025 never loaded; postseason excluded.
Per game: g = |margin - fixed| - |margin - original| (negative = the fixed edge helps).
Quantity: Delta = mean g (weeks 5-8) - mean g (weeks 9-14), pooled over 2017-2024.
Uncertainty: (season, week) block bootstrap within each week band, 2,000 reps, seed 20261231.
Verdict (H: the fixed edge helps more early): supported if Delta's 95% CI is entirely below 0; contradicted if entirely
above 0; inconclusive otherwise.
Secondary (descriptive): mean g by band and by season; mean in-season h by band.
