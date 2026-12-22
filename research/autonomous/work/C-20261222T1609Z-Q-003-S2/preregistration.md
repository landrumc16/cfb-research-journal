# Preregistration: C-20261222T1609Z-Q-003-S2

Question: Is defensive blue-chip share (defensive recruits only, from the retained recruiting classes) a stronger
predictor of run-defense quality than overall blue-chip share?

Step 1 (coverage, decides whether step 2 can run): coverage.py inspects the retained recruiting data
(research/v6/foundation.json.gz team-season `recruiting` blocks and their source records in research/v6/sources.json)
for any position field that would let defensive recruits be separated. No web requests; no 2025 data used for analysis.

Step 2 (only if step 1 finds position-level or defensive-only team aggregates for 2015-2024 classes):
FBS regular-season team-seasons 2019-2024 (2020 shown with and without). Outcome: Q-003 run-defense quality
percentile (q3.defense_table). Compare, by team-clustered bootstrap (2,000 reps, seed 20261222), the out-of-sample
(leave-one-season-out) R^2 of run-defense quality on four-class defensive blue-chip share against four-class overall
blue-chip share. Supported if the defensive-share R^2 exceeds the overall-share R^2 with the 95% CI of the difference
above 0; contradicted if the CI is below 0; otherwise inconclusive.

If step 1 finds no such field, the verdict is suspended and the gap is recorded; acquiring player-level recruit
records (person-level, from a host not in the approved register) needs owner approval and goes to ESCALATIONS.md.
