# Preregistration: C-20270102T0008Z-Q-067 (desk A, 2027-01-02; committed and pushed before any conference Brier is computed)

**Question.** Was the weak 2026 weeks 5-8 forecasting of same-conference FBS games spread across conferences or
concentrated in a few? FBS-vs-FBS regular season; 2025 never loaded. Conference level only; no team names written.

**Data and code.** games(), ridge() and Phi from C-20261223T1608Z-Q-025-S1/replay.py; the no-prior replay exactly as in
C-20270101T2007Z-Q-066/links.py (penalty 3.0, home edge 2.5 fixed when no past games, Phi(m/16), ties dropped), weeks 5-8.
Conference = team_conf from research/v8/team-games/{s}.json.gz; a game is same-conference if both teams share a
non-independent conference label.

**Eligible conferences.** Labels present in 2026 with at least 3 seasons among 2016-2019 and 2021-2024 having at least
10 same-conference weeks 5-8 games (2020 reported, not used as a reference).

**Measures.** Per conference and season: Brier of same-conference weeks 5-8 games. Reference = median and maximum of that
conference's eligible seasons. Excess_c = n_2026,c x (Brier_2026,c - reference median_c).

**Rule** (H: the 2026 weakness was spread across conferences).
- Supported if at least half of eligible conferences have 2026 Brier above their reference median AND no single
  conference contributes more than 40% of the summed positive excess.
- Contradicted if fewer than half are above their median OR one conference contributes more than 60% of the summed
  positive excess.
- Inconclusive otherwise.

**Secondaries (descriptive).**
- Number of conferences above their own maximum.
- Overall 2026 same-conference weeks 5-8 Brier leaving out each conference in turn.

**Limits.** No web, no CFBD, no reserved samples. Small per-conference samples (about 15-30 games); descriptive.
