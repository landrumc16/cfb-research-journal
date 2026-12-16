# C-20261216T2008Z-Q-024 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question (Q-024): how closely did the frozen 2026 preseason priors track the 2026 end-of-regular-season ratings for FBS
teams, and which prior inputs (previous rating, recruited talent, returning production, new head coach) carried the
largest errors?

Data (retained only; no web, no CFBD). research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz
(production overlay, public copy; taken after the last automated run, Nov 29, 2026):
 - PreseasonPrior tab: per team the frozen inputs (2025 end-of-season rating, talent z, returning-production z,
   new-head-coach flag) and the 2026 prior (columns A-F).
 - Results SOS tab: "results-only ratings, built from this season's games only (no preseason or prior-year data)" =
   the PRIMARY end-of-regular-season target. It contains no prior, so prior/target agreement is not inflated.
 - Secondary target (descriptive only): Teams tab final adaptive rating (column T), which shrinks toward the prior
   and so overstates agreement, and data/season-2026-report.json ratings (production, 2026-12-14 data).
Reserved-sample handling: the 2025 end-of-season rating is used only as the frozen input field already inside the
2026 prior; no 2025 game, week or result data is loaded (R-2025-W6-14). Postseason games are not used (R-POST).

Primary measures (FBS teams with a numeric prior and a results-only rating):
 - Pearson and Spearman r of prior vs results-only rating; calibration line results = a + b * prior; RMSE after it.
 - Calibrated error e = results - (a + b * prior). OLS of e on the four inputs: last rating and talent z and
   returning z standardised over the sample (points of error per SD), new head coach as 0/1 (points). A coefficient
   different from zero means the prior under- (positive) or over- (negative) weighted that input relative to the
   others in 2026. Team bootstrap, 2,000 reps, seed 20261216; record how often each input has the largest |coef|.
Decision rule (H: "at least one input was clearly mis-weighted in 2026, and one input carried the largest error"):
 - supported    : at least one coefficient CI excludes 0, and one input has the largest |coef| in >= 90% of reps
 - mixed        : at least one coefficient CI excludes 0, but no input reaches 90%
 - contradicted : all four coefficient CIs lie within (-1.5, +1.5) points (no material mis-weighting)
 - inconclusive : otherwise
Descriptive: the ten largest |e| teams with their inputs; the same regression against the secondary targets; error by
new-head-coach group. One season of about 136 teams; association only; the frozen engine is not changed.
