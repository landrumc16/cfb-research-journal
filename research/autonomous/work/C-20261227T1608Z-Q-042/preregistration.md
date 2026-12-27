# Preregistration: C-20261227T1608Z-Q-042 (committed and pushed before any forecast residual is computed)

Question: in the archived 2026 production forecasts (weeks 9-15, regular-season FBS-vs-FBS games), did teams coming
off a bye (13+ days of rest) beat the published forecast margin more than teams on normal rest?

Data: data/pregame-2026-history.json (one archived forecast per game id: home_margin, forecast_recorded_at), matched
by game id to research/v8/team-games/2026.json.gz regular-season FBS-vs-FBS games. Only forecasts recorded before the
game date are used (others dropped and counted). Rest = days since each team's previous 2026 regular-season game
(FCS opponents included), from team-game dates; bye = 13+ days, normal = 6-12, short = under 6.
Residual e = actual home margin - forecast home_margin. In games with one team on a bye and the other on normal rest,
take the residual from the bye team's side.
Quantity: D = mean bye-side residual. Game bootstrap, 2,000 reps, seed 20261227.
Verdict (H: bye teams beat the forecast): supported if D's 95% CI is entirely above 0; contradicted if entirely below
0; inconclusive otherwise; suspended if fewer than 30 bye-vs-normal games.
Secondary (descriptive): mean residual in normal-vs-normal games; the bye side's mean forecast margin and actual margin;
the same restricted to forecasts recorded at least 24 hours before the game date.
2025 never opened; postseason excluded. This evaluates preserved forecasts and fits nothing.
