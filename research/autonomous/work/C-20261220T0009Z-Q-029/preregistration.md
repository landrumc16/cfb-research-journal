# Q-029 preregistration (committed and pushed before any result is computed)

Question: does the incumbent's schedule adjustment systematically over- or under-rate teams whose conferences play few
non-conference games against other conferences' top teams, judged by the following season's cross-conference results
(2016-2024, 2026; 2025 excluded)?

Data limits stated in advance (from file inspection, no outcome computed):
 - The incumbent's own end-of-season ratings for 2016-2024 are not retained (research/v6/incumbent-baseline.json:
   'historical_incumbent_replay unavailable'). The v8 retrospective replay of the incumbent method keeps each game's
   pregame rating gap (research/v8/challenger-features.json.gz, x.gap; includes home field; weeks 4+, teams with >= 3
   prior games). Late-season incumbent-method ratings are recovered from those gaps (below). Labelled a reconstruction
   of a retrospective replay, not the published model.
 - Pairs s -> s+1: 2016->17 ... 2023->24. 2024->2025 and 2025->2026 would use 2025 (R-2025-W6-14) and are excluded;
   2026 therefore has no pair. Postseason excluded (R-POST).

Steps:
 1. R_s: for each season s, least squares on v8 replay games in weeks >= 10: gap = R_home - R_away + H * site
    (site +1 at home, 0 neutral per team-game rows), H fitted, ratings centred. Teams with < 3 such games dropped.
 2. Conference (team_conf in season s team-game rows; FBS conferences only, independents excluded). Exposure E_{c,s}:
    among conference c's FBS-vs-FBS regular-season games in season s against other FBS conferences, the share against
    opponents ranked in the top 25 of R_s.
 3. Outcome: season s+1 FBS-vs-FBS regular-season games between teams of different conferences, both rated in R_s and
    both in the same conference in s and s+1. Residual from the perspective of each team: margin - (a + b*(R_s,team -
    R_s,opp) + h*site), a, b, h fitted pooled over all such games. Conference-season outcome = mean residual of its teams'
    games (each game counted once per side).
 4. Primary: OLS of conference-season mean residual on E_{c,s}, weighted by number of games; conference-clustered
    bootstrap (resample conferences), 2,000 reps, seed 20261220. Effect = slope * (E at 90th pct - E at 10th pct).
Hypothesis H: low-exposure conferences are over-rated (negative next-season residual): slope > 0.
 - supported    : effect CI lower bound > 0 and effect >= 2 points
 - contradicted : effect CI inside (-2, +2) points
 - inconclusive : otherwise
Descriptive: per-conference mean residual pooled over pairs; the same with exposure measured as cross-conference games
per team (any opponent). Association only; the production model is not changed.
