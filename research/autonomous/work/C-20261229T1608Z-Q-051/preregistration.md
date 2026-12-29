# Preregistration: C-20261229T1608Z-Q-051 (committed and pushed before any subgroup upset rate is computed)

Question: in 2026 FBS-vs-FBS regular-season games where one team's season-to-date scoring margin was 10+ points
better (weeks 5-14), did upsets come disproportionately from road favourites, short rest, or late-season weeks,
compared with 2016-2024?

Data: game records from C-20261228T2012Z-Q-047/upsets.py season() (reused: weeks 5-14, both teams with 2+ prior FBS
games, unequal measures, no ties), restricted to a 10+ point gap; the record's lower_site gives the underdog's site.
Rest: days since each team's previous regular-season game (all opponents) from research/v8/team-games dates; short
under 6, bye 13+, normal otherwise. Inputs are public research/v8 files only (no data/knowledge/acquired file).
2025 never opened; postseason excluded.
Subgroups: favourite on the road (underdog at home) vs favourite at home (underdog away); weeks 5-9 vs 10-14;
favourite on short rest or bye vs normal rest.
Quantity per subgroup: excess = 2026 upset rate - pooled 2016-2024 upset rate.
Primary: DiD = excess(favourite on the road) - excess(favourite at home). Game bootstrap within 2026 and within the
pooled seasons, 2,000 reps, seed 20261229.
Verdict (H: the 2026 excess came disproportionately from road favourites): supported if DiD's 95% CI is entirely
above 0; contradicted if entirely below 0; inconclusive otherwise.
Secondary (descriptive): excess by week band and by favourite rest category, with the same bootstrap; subgroup counts.
