"""Independent review check for C-20261220T0408Z-Q-016 (not part of the finding). Uses only the finding's own output.
Reliability ceiling: if a fraction q of half-season 'finish' variance is binomial noise, a perfectly stable true trait
can show a split-half correlation of at most about 1 - q. Compares the preregistered 0.20 bar with that ceiling and
reports the noise-corrected r = r / (1 - q) with its interval mapped the same way (approximate; q treated as fixed).
For full seasons (about twice the close-late plays) the noise share is approximated by halving the noise variance.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261220T0408Z-Q-016/review_checks.py
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
d = json.load(open(ROOT / 'research/autonomous/work/C-20261220T0408Z-Q-016/finish.json'))
o = d['within_season_offense']; q = o['noise_share']; ceil = 1 - q
true_var = o['finish_var_pp2'] - o['late_binomial_noise_pp2']
full_rel = true_var / (true_var + o['late_binomial_noise_pp2'] / 2)
ss = d['season_to_season_offense_descriptive_not_independent_of_C2']['same_coach']
out = {'half_season_noise_share': q, 'half_season_reliability_ceiling': round(ceil, 3), 'preregistered_bar': 0.20,
       'bar_exceeds_ceiling': 0.20 > ceil,
       'within_season_r': o['r'], 'within_season_r_noise_corrected': round(o['r'] / ceil, 2),
       'within_season_ci_noise_corrected': [round(x / ceil, 2) for x in o['ci95']],
       'full_season_reliability_approx': round(full_rel, 3),
       'same_coach_season_to_season_r': ss['r'], 'same_coach_r_noise_corrected_approx': round(ss['r'] / full_rel, 2),
       'same_coach_ci_noise_corrected_approx': [round(x / full_rel, 2) for x in ss['ci95']]}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
