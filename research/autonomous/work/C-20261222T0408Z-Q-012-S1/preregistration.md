# C-20261222T0408Z-Q-012-S1 preregistration (committed and pushed before any result is computed; commit time is authoritative)

Question: among underdog wins with the explosive edge but not the success edge (C-20261216T0010Z-Q-012), is the
explosive edge mainly in dropback or in rushing explosives, compared with favorite wins?

Seen before: Q-012's overall shares (explosive-only wins 18.9% of underdog wins, 11.2% of favorite wins) and this desk's
review of it. The split of the explosive edge into dropback and rushing parts has not been computed.

Data and definitions: exactly Q-012's sr_vs_ex.py season() games (2016-2024 and 2026 regular season, FBS vs FBS, both
sides >= 30 rush + dropback, ties excluded; favorite from season-to-date points with a 2.5-point home term, both teams
>= 3 prior games, |expected| >= 0.5). 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST). For each such game
the team-game rows supply db_expl, rush_expl and plays for both sides.
Explosive-only win (EX-only): the winner had the higher explosive rate (expl / plays) and not the higher success rate.
In each EX-only win: pass gap = winner db_expl/plays - loser db_expl/plays; rush gap likewise with rush_expl; the two sum
to the explosive-rate gap.
Statistic per group (underdog EX-only wins; favorite EX-only wins): pass share P = sum(pass gap) / sum(pass gap + rush
gap). Primary: D = P_underdog - P_favorite. Bootstrap over games (2,000 reps, seed 20261222).
Decision rule (H: "underdog explosive-only wins lean more on dropback explosives than favorite explosive-only wins"):
 - supported    : D CI lower bound > 0
 - contradicted : D CI upper bound < 0
 - inconclusive : otherwise
Descriptive: P in each group with CIs (P > 0.5 means mainly dropback); mean pass and rush gaps per group; the same
shares for all underdog and all favorite wins. Association only.
