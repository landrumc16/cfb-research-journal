# Preregistration: C-20261230T0808Z-Q-055 (committed and pushed before any favourite residual is computed)

Question: did 2026 home favourites of 10+ points (no-prior replay, weeks 5-14, FBS-vs-FBS regular season) lose more
often than in 2016-2024 because the replay's home edge was too large for 2026?

Premise note: the no-prior replay (C-20261228T0412Z-Q-044/predictability.py, reused) already refits its home edge
each week on that season's games to date, so a 2026-only home edge is built in. This cycle therefore tests the
question's substance directly: (1) whether 2026 home favourites underperform beyond 2016-2024, (2) whether road
favourites show the mirror image (which a too-large home edge would cause), and (3) whether the season-to-date home
edge exceeded the full-season home edge in 2026 more than in other seasons.

Data: run(s, False) patched only to keep the predicted margin m, the site flag and the home edge h used.
Seasons 2016-2024 and 2026; 2025 never loaded; postseason excluded.
Home favourites of 10+: m >= 10 at a true home site. Road favourites of 10+: m <= -10 at a true home site.
Residual from the favourite's side: (margin - m) for home favourites, -(margin - m) for road favourites.
Primary: mean residual of 2026 home favourites of 10+ (R_home). Week-block bootstrap for 2026, 2,000 reps, seed
20261230.
Verdict (H: 2026 home favourites underperformed beyond 2016-2024): supported if the 2026 CI upper bound of R_home is
below the 2016-2024 minimum of season means; contradicted if the 2026 point estimate is at or above that minimum;
inconclusive otherwise.
Secondary (descriptive): R_road per season; home favourites' and road favourites' win rates; per season, the mean h
used in weeks 5-14 and the full-season h (same ridge, penalty 3.0, all weeks 1-14).
