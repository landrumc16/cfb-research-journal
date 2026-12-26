# Preregistration: C-20261226T0008Z-Q-037-S1 (committed and pushed before any half-by-half margin is computed)

Question: using research/archive/verified/ncaa/ncaa_mfb_linescore_2026.csv.gz (2026 quarter scores), is the power
side's margin against non-power opponents in 2026 regular-season cross-conference games concentrated in the second
half? Descriptive; stop below 15 games.

Scope note: there are no replay gaps for 2026, so this concerns raw scoring margin by half, not the residual against a
gap studied in C-20261224T0412Z-Q-029-S1. It asks only where in the game power teams built their margin.

Data: research/v8/team-games/2026.json.gz, regular season, FBS vs FBS, cross-conference. Power = team_conf in SEC,
Big Ten, Big 12, ACC; non-power = any other FBS conference or FBS Independents, with Notre Dame games excluded
(its power status is ambiguous). Quarter scores joined by espn_game_id = game_id; each linescore side is matched to
the team-game row whose points for equal the linescore final. Games whose quarter sums do not equal the final
(beyond overtime periods 5+) are dropped and counted. 2025 files never opened; postseason excluded.

Per game, from the power side: H1 = (Q1+Q2) margin, H2 = (Q3+Q4) margin; overtime excluded from both.
Quantity: D = mean(H2 - H1). Bootstrap over games, 2,000 reps, seed 20261226.
Verdict (H: concentrated in the second half): supported if D's 95% CI is entirely above 0; contradicted if entirely
below 0; inconclusive otherwise; suspended if fewer than 15 games.
Secondary (descriptive): mean H1 and H2; share of games where the power side won the second half; the same restricted
to weeks 4-14 and to Group of Five opponents; by quarter.
