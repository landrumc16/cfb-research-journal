# Preregistration: C-20261225T0008Z-Q-035 (committed and pushed before any association is computed)

Question: is a team's net return-touchdown points per game associated with its recruiting talent (retained team
recruiting aggregates in research/v6/foundation.json.gz), 2016-2024 regular season, beyond power-conference membership?

Data: net return-TD points per game exactly as C-20261224T1225Z-Q-032's season() (reused; D4 regular-season-only
special-teams counts, overlay checked against production main this cycle). Talent: four-class blue-chip share
(classes s-3..s, weighted by class size, as in C-20261222T1208Z-Q-003-S1), which the foundation supports for target
seasons 2019-2024; power membership from the v8 challenger-feature flags (available 2017-2024). So the sample is FBS
team-seasons 2019-2024. 2025 never opened; postseason excluded.

Model: ret_td ~ 1 + power + blue4_sd + season fixed effects, where blue4_sd is blue-chip share in standard deviations.
Quantity: the blue4_sd coefficient (points per game per SD). Team-clustered bootstrap, 2,000 reps, seed 20261225.
Verdict (H: talent is associated with return-TD points beyond power membership): supported if the CI lies entirely
above 0; contradicted if entirely below 0; inconclusive otherwise.
Secondary (descriptive): return-TD points scored and allowed separately; the same model for FG points over expectation
as a comparison (kicking should depend less on roster talent); blue4 without the power term; the correlation of blue4
with power.
