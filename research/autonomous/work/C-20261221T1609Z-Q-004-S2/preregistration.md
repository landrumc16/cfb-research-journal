# C-20261214T0815Z-Q-004-S2 preregistration (committed and pushed before any result is computed)

Question: is the installation-horizon correlation between year-1 and year-3 offensive excess (r = 0.40) larger than
ordinary program windows conditioned on reaching year 3 would show?

Source of r = 0.40 (internal, context only): research/v10/identity/coaching-transitions.json installation_horizon,
ppd_adj, n = 143 tenure starts, built from adjusted-identity.json, whose season coverage may include 2025 and
postseason games. This cycle does NOT load those files; it rebuilds both sides from regular-season data only.

Data (retained only; no web, no CFBD): research/v8/team-games 2016-2024 via research/v10/identity/portability_study.py
season_table restricted to regular-season games (as C-20261214T0815Z-Q-004 did); offensive percentiles ppd_adj (primary),
pass_sr_adj, rush_sr_adj (descriptive). Coaching: research/v6/foundation.json.gz (unambiguous dominant coach,
consecutive_observed_seasons, same_dominant_coach_as_prior_season). 2025 never loaded (R-2025-W6-14); postseason
excluded (R-POST).
Excess_k for a window starting s0 = pct(s0+k-1) - (50 + rho_k * (pct(s0-1) - 50)), rho_k = all-program lag-k correlation
(2016-2024 regular-season tables), k = 1, 3.
Tenure windows: unambiguous coach with tenure year 1 at s0, 2 at s0+1, 3 at s0+2 (reached year 3); s0 = 2017-2022.
Null windows: unambiguous coach with same_dominant_coach_as_prior_season True at s0, s0+1 and s0+2 (continuing coach,
tenure year >= 2 at s0; the program 'reaches year 3' of the window under the same coach); s0 = 2017-2022.
Statistic: D = r_tenure(excess_1, excess_3) - r_null(excess_1, excess_3) for ppd_adj; team-clustered bootstrap (resample
teams; both groups together), 2,000 reps, seed 20261221.
H: the year-1/year-3 link is larger for new staffs than for ordinary continuing-coach windows.
 - supported    : D CI lower bound > 0
 - contradicted : D CI upper bound < 0.10
 - inconclusive : otherwise
Descriptive: r_tenure and r_null with CIs; pass_sr_adj and rush_sr_adj; year-3 excess by sign of year-1 excess in each
group. Association only.
