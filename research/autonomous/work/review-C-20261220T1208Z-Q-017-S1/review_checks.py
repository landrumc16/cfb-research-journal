"""Independent review check for C-20261220T1208Z-Q-017-S1 (not part of the finding).
The finding's M1 uses tal_s and d_tal = tal_{s+1} - tal_s. That is a reparametrisation of tal_s and tal_{s+1}:
coef(tal_s | d_tal form) = coef(tal_s) + coef(tal_{s+1}) in the levels form, and coef(d_tal) = coef(tal_{s+1}). This
script fits the levels form on the finding's own rows, with the same bootstrap, to show how the reading changes.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261220T1208Z-Q-017-S1/review_checks.py
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261220T1208Z-Q-017-S1/arrivals.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rows = m.build()
for r in rows: r['tal1'] = r['tal'] + r['d_tal']
cols = ['eff', 'tal', 'tal1', 'ret']
def f(rs):
    b = m.ols(rs, cols); return [b[k] for k in cols]
by = defaultdict(list)
for r in rows: by[r['team']].append(r)
teams = sorted(by); rng = np.random.default_rng(20261220); B = []
for _ in range(2000): B.append(f([r for i in rng.integers(0, len(teams), len(teams)) for r in by[teams[i]]]))
B = np.array(B); pt = f(rows)
out = {'pairs': len(rows), 'corr_tal_s_tal_s1': round(float(np.corrcoef([r['tal'] for r in rows], [r['tal1'] for r in rows])[0, 1]), 3),
       'levels_form': {k: {'coef': round(float(pt[j]), 3), 'ci95': [round(float(np.percentile(B[:, j], q)), 3) for q in (2.5, 97.5)]} for j, k in enumerate(cols)},
       'check_sum_equals_finding_c1': round(float(pt[1] + pt[2]), 3)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
