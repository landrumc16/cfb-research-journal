# Q-028 preregistration (committed and pushed before any result is computed)

Question: is the 2026 over-weighting of returning production (C-20261216T2008Z-Q-024) also present when roster
turnover is measured by its parts (returning offensive vs defensive production; transfer-portal and recruiting-class
inflow as team aggregates where retained), for 2017-2024 and 2026 with 2025 excluded?

Scope limits stated in advance (from file inspection only, no outcome computed):
 - data/knowledge/acquired/returning-YYYY.json holds OFFENSIVE returning production only (percentPPA and its passing,
   rushing and receiving parts), 2014-2025; there is no defensive returning production and no 2026 file -> the defensive
   part is unknown [U] and 2026 cannot be decomposed.
 - 2026 also needs a 2025 rating; computing one would load reserved 2025 games (R-2025-W6-14; owner ruling 2026-12-19),
   so 2026 is excluded from this test.
 - data/knowledge/acquired/portal-YYYY.json is team-level (transfers_in, transfers_out, net), 2021-2026; whether
   portal-s counts moves into season s is not documented [U]; it is read as inflow for season s.
 Panel: target seasons 2017-2024 (prior seasons 2016-2023). No 2025 file is opened.

Variables (FBS teams with all inputs):
 - R_s: results-only rating, least-squares margin model on FBS-vs-FBS regular-season games of season s (margin =
   r_home - r_away + h * home, h estimated, ridge 0.01, centred). R_{s-1} the same for the previous season.
 - talent_z: four-class talent (player-weighted mean publisher grade of classes s-3..s, research/v6/foundation),
   z within season.
 - ret_z: returning offensive production percentPPA (returning-s), z within season; parts pass_z, rush_z, recv_z from
   percentPassingPPA, percentRushingPPA, percentReceivingPPA.
 - class_z: recruiting class s mean publisher grade, z within season.
 - portal_net_z, portal_in_z: z within season, seasons 2022-2024 only.
Target scale: y = R_s / SD(R_s pooled). Workbook comparator: the 2026 prior's returning weight +1.60 rating points
per SD over the 2026 results-only target SD 10.62 = 0.151 target-SD per SD (C-20261216T2008Z-Q-024), approximate.

P1 (primary): OLS y ~ R_{s-1}/SD + talent_z + ret_z, pooled 2017-2024, team-clustered bootstrap 2,000 reps,
seed 20261219. beta_ret = coefficient on ret_z.
Verdict for H ("the returning-production over-weighting recurs in 2017-2024"):
 - supported    : beta_ret CI upper bound < 0.151 (actual weight below the workbook's)
 - contradicted : beta_ret CI lower bound > 0.151
 - inconclusive : otherwise
P2 (descriptive, no verdict weight): replace ret_z by pass_z, rush_z, recv_z; add class_z; for 2022-2024 add
portal_net_z (and portal_in_z separately); coefficients with clustered CIs. Sensitivity: P1 without target seasons
2020 and 2021. Association only; the production prior is not changed.

## Pre-analysis correction (committed before any coefficient was computed)

The first run stopped with an error before any model was fitted: four-class talent (classes s-3..s) exists only from
2019 in research/v6/foundation.json.gz (recruiting classes start in 2016), so target seasons 2017 and 2018 have no
complete inputs. The panel is therefore target seasons 2019-2024 (prior seasons 2018-2023). Everything else is
unchanged; the 2020/2021 sensitivity becomes "without target seasons 2020 and 2021" on the 2019-2024 panel.
