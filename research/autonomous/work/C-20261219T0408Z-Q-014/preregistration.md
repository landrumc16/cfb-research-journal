# C-20261219T0408Z-Q-014 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question (Q-014): is third-down conversion rate above what a team's early-down success predicts a persistent team trait
(repeatable from one half-season to the next) or mostly noise that regresses?

Deviation stated in advance: team-game rows have no down split. Early-down success is approximated by success on
non-third-down plays, (succ - third_conv) / (plays - third), treating a third-down conversion as a successful third-down
play (fourth-down plays stay in the denominator). The proxy is labelled as such; true early-down success is unknown [U].

Data. research/v8/team-games, regular season, FBS vs FBS, has_plays, >= 30 rush + dropback, third >= 1. Seasons
2016-2024 and 2026; 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). Ledger disclosure: these seasons were
used by earlier style-clash and autonomous cycles (C-20261216T0812Z-Q-020 used third-down share as an outcome); none
tested the persistence of third-down conversion beyond early-down success.

Halves. Each team-season's eligible games sorted by date; first floor(n/2) games = half A, the rest = half B; both
halves need >= 4 games. Per half: conversion rate = sum third_conv / sum third; early-down proxy = sum(succ - third_conv)
/ sum(plays - third). Offense primary; defense (opponents' rows) descriptive.
Residual. Within each season, OLS across team-halves of conversion rate on the early-down proxy (fitted on A and B halves
together); residual = conversion above what early-down success predicts.
Primary statistic: Pearson r between a team's half-A and half-B residuals (offense), pooled over team-seasons.
Positive control: the same split-half r for the early-down proxy itself.
Uncertainty: team-season bootstrap, 2,000 reps, seed 20261219.
Decision rule (H: "residual third-down conversion is a persistent team trait"):
 - supported    : r >= 0.20 and CI lower bound > 0
 - mixed        : CI lower bound > 0 and r < 0.20 (real but weak persistence; mostly noise)
 - contradicted : CI upper bound < 0.20 (mostly noise that regresses)
 - inconclusive : otherwise
Descriptive: defense split-half r; expected split-half r from binomial noise alone (share of residual variance that
sampling noise explains); season-to-season r of full-season residuals for consecutive seasons 2016->17 ... 2023->24
(no 2024->2026 pair). Association only.
