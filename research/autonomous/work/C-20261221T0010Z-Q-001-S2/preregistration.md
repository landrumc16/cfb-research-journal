# C-20261214T0202Z-Q-001-S2 preregistration (committed and pushed before any result is computed)

Question: is season-to-season tempo (seconds per play) more or less noise-dominated than run share under an unchanged
head coach?

Existing knowledge (not a duplicate): C-20261214T0202Z-Q-001 studied CLOSE-GAME run share (same-coach r 0.663) and
reported that full-season run share predicts next season's close-game share at 0.701; C-20261214T1610Z-Q-003 reported
opponent-adjusted tempo PERCENTILE lag-1 r 0.630 under continuity on its own pairs. No cycle compared full-season tempo
and run share on the same team-season pairs or their within-season reliability.

Data (retained only; no web, no CFBD): research/v8/team-games, regular season, FBS vs FBS, has_plays, >= 30 rush+dropback.
Seasons 2016-2024 (pairs 2016->17 ... 2023->24; 2025 never loaded, R-2025-W6-14; no 2024->2026 pair); postseason
excluded (R-POST). Same head coach: research/v6/foundation.json.gz coaching.same_dominant_coach_as_prior_season is True
for season s+1 (unambiguous dominant coach).
Per team-season (>= 6 eligible games): tempo = sum drive_secs / sum drive_plays (seconds per offensive play on drives;
lower = faster); run share = sum rush / sum (rush + db).

Primary: D = r_lag(tempo) - r_lag(run share), Pearson lag-1 correlations across the same same-coach pairs (both
measures available in both seasons). Team-clustered bootstrap, 2,000 reps, seed 20261221.
H: tempo is less noise-dominated (more persistent) than run share under an unchanged coach.
 - supported    : D CI lower bound > 0
 - contradicted : D CI upper bound < 0 (tempo noisier than run share)
 - inconclusive : otherwise
Descriptive: within-season split-half reliability (games split by date into halves, Spearman-Brown corrected) for both
measures; the same lag-1 comparison for changed-coach pairs; r_lag without 2020-touching pairs. Association only.
