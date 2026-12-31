"""Independent review checks for C-20261230T2012Z-Q-056-S1 (not part of the finding).
1. Baseline: the conference part's share of the schedule-strength variance LEVEL in each season (var_a / var_ss,
   from the finding's decompose.json), to judge whether a ~0.96 share of the RISE is informative.
2. Count of FBS teams whose team_conf label differs from the previous retained season (2021-22, 2022-23, 2023-24,
   2024-26; data labels, not verified conference facts).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261230T2012Z-Q-056-S1/review_checks.py
"""
import gzip, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
d = json.load(open(ROOT / 'research/autonomous/work/C-20261230T2012Z-Q-056-S1/decompose.json'))['by_penalty']
level = {p: {s: round(v['var_a'] / v['var_ss'], 3) for s, v in d[p]['components'].items()} for p in d}
c = lambda s: {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
moves = {}
for a, b in ((2021, 2022), (2022, 2023), (2023, 2024), (2024, 2026)):
    A, B = c(a), c(b); moves[f'{a}_to_{b}'] = sum(1 for t in B if A.get(t) != B[t])
out = {'conference_share_of_variance_level': level, 'teams_with_changed_conference_label': moves}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
