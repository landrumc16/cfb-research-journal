"""Independent review check for C-20261221T0408Z-Q-002-S1 (not part of the finding).
Replaces the ill-behaved passing PPA share with returning passingUsage (share of passing plays by returning players,
bounded 0-1, same retained files) and repeats the finding's comparison on its own rows: A_P' = 1 - c_P'/c0 vs A_T,
team-clustered bootstrap with the finding's seed.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261221T0408Z-Q-002-S1/review_checks.py
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261221T0408Z-Q-002-S1/qb_continuity.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rows = m.build(); use = {}
for s in range(2017, 2025):
    for t, v in json.load(open(ROOT / f'data/knowledge/acquired/returning-{s}.json'))['data'].items():
        use[(m.canon(t), s)] = v.get('passingUsage')
rows = [dict(r, pu=100 * use[(r['team'], r['s'])]) for r in rows if use.get((r['team'], r['s'])) is not None]
def fit(rs):
    c0 = m.coef(rs, ['y0', 'change'])['change']; ct = m.coef(rs, ['y0', 'change', 'rt'])['change']
    mu = m.coef(rs, ['y0', 'change', 'pu']); cu = mu['change']
    return {'c0': c0, 'A_T': 1 - ct / c0, 'A_usage': 1 - cu / c0, 'D': (1 - cu / c0) - (1 - ct / c0), 'b_usage': mu['pu']}
by = defaultdict(list)
for r in rows: by[r['team']].append(r)
teams = sorted(by); rng = np.random.default_rng(20261221); B = defaultdict(list)
for _ in range(2000):
    for k, v in fit([r for i in rng.integers(0, len(teams), len(teams)) for r in by[teams[i]]]).items(): B[k].append(v)
pt = fit(rows)
out = {'rows': len(rows), 'passing_usage_range_pct': [round(min(r['pu'] for r in rows), 1), round(max(r['pu'] for r in rows), 1)],
       **{k: {'value': round(float(v), 3), 'ci95': [round(float(np.percentile(B[k], q)), 3) for q in (2.5, 97.5)]} for k, v in pt.items()}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
