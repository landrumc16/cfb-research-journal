# C-20261231T2012Z-Q-060 preregistration (desk B, 2026-12-31, before any decomposition is computed)

**Question.** Is the 2023-to-2026 rise in between-conference strength spread explained by membership composition or by
changes in team strength? Both orders of the comparison are reported. Penalties 0.01, 1.0 and 3.0. FBS-vs-FBS
regular season. 2025 is never loaded. League level only.

**Data.**
- games(), ridge() and conf() from C-20261230T1212Z-Q-056/schedule.py, imported without its output.
- Common teams: FBS in both 2023 and 2026, in a conference other than FBS Independents in both years.
- Ratings R23 and R26 come from separate season fits at each penalty.

**Spread V(R, K).** Team-weighted variance of conference mean ratings over the common teams, using membership K.
Conferences need at least 6 common teams under that K.

**Deviation, stated in advance.** No split-half correction is applied. It is defined for actual structures only, and
reliabilities in C-20261231T1212Z-Q-057-S1 were 0.93-0.97 in both 2023 and 2026.

**Decomposition.** Total = V(R26, K26) - V(R23, K23).
- Order A:
  - composition = V(R26, K26) - V(R26, K23);
  - strength = V(R26, K23) - V(R23, K23).
- Order B:
  - composition = V(R23, K26) - V(R23, K23);
  - strength = V(R26, K26) - V(R23, K26).
- Composition share = composition / total, computed only when total > 0.

**Rule.**
- Supported (composition explains most) if the composition share exceeds 0.5 in both orders at all three penalties.
- Contradicted if it is below 0.5 in both orders at all three.
- Inconclusive otherwise, including total <= 0 at any penalty.

**Secondaries (descriptive).** The four V values per penalty, and the number of common teams and of those that moved.

**Limits.** No web, no CFBD.
