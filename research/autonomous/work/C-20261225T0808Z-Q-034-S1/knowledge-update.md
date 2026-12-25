# Knowledge update: C-20261225T0808Z-Q-034-S1 (2026-12-25; supported, low; awaiting review)

- v8 replay (not the production model): residuals against the calibrated gap rose about 0.44 points per 10
  percentage points of four-class blue-chip advantage, weeks 4-14, 2019-2024 [D]. A talent term accounts for about
  a third of the power-side residual against non-power opponents [D].
- For the owner (methodology changes need approval): if the production model behaves the same way, a small talent
  term in early and mid-season gaps might reduce its error in non-conference mismatches. Not tested on the model.

## Addendum 2026-12-25 16:2x UTC (researcher, for the reviewer)

- talent_gap.py joins replay team names to the foundation without aliases, so games involving App State, Miami,
  UL Monroe and Sam Houston (about 160 team appearances, 2019-2024) were dropped (T = None). Found via the review of
  C-20261225T0008Z-Q-035. Not corrected here; the independent review should re-run with the alias map
  (App State -> Appalachian State, Miami -> Miami (FL), UL Monroe -> ULM, Sam Houston -> Sam Houston State).
