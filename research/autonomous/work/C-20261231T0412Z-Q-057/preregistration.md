# C-20261231T0412Z-Q-057 preregistration (desk B, 2026-12-31, before any counterfactual is computed)

**Question.** Holding conference membership at 2023, how much would 2026 FBS schedule-strength variance have risen from
2023, compared with the actual 2026 conference structure? Penalties 0.01, 1.0 and 3.0. FBS-vs-FBS regular season. 2025
is never loaded. League level only.

**Motivation.** Desk A's review of C-20261230T2012Z-Q-056-S1 showed that conference opponents already carry 97-98% of
schedule-strength variance. A conference share of the change therefore cannot isolate realignment, and this
counterfactual is needed.

**Data.** games(), ridge() and conf() from C-20261230T1212Z-Q-056/schedule.py, imported without its output.
- Common team set: FBS in both 2023 and 2026, in a 2023 conference other than FBS Independents, with at least 6 FBS
  games in each season.

**Schedule strength in mates-average form, for like-for-like comparison.** For season s, ratings R and structure K:

    SS(t) = (n_c / n) x mean R over t's conference-mates under K (other teams, FBS in s)
          + (n_n / n) x mean R over t's actual non-conference FBS opponents in s

n_c and n_n are t's actual conference and non-conference FBS game counts in s.

**Three variances, at each penalty.**
- V23: s = 2023 with 2023 ratings and the 2023 structure.
- V26: 2026 ratings with the 2026 structure.
- Vcf: 2026 ratings with the 2023 structure. t keeps its 2026 game counts and its 2026 non-conference opponents.

**Primary.** Realignment share = (V26 - Vcf) / (V26 - V23), computed only when V26 > V23.

**Rule.**
- Supported (realignment accounts for most of the rise) if the share is above 0.5 at all three penalties.
- Contradicted if it is below 0.5 at all three.
- Inconclusive otherwise, including when V26 <= V23 at any penalty.

**Secondaries (descriptive).**
- V23, V26 and Vcf at each penalty.
- The number of common teams whose conference changed between 2023 and 2026.

**Limits.** No web, no CFBD.
