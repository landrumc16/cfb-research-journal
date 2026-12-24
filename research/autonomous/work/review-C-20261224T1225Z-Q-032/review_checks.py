"""Independent review checks for C-20261224T1225Z-Q-032 (not part of the finding).
1. Spearman rank correlation for both measures (robust to a few extreme seasons).
2. Partial correlation of each measure with its next-season value, controlling for offensive success rate in both
   seasons (does persistence just reflect team quality?).
Team-clustered bootstrap, 2,000 reps, seed 20261225.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261224T1225Z-Q-032/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1225Z-Q-032/persistence.py'
code = src.read_text().split('\ndef r_and_slope')[0]
assert 'write_text' not in code
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
pairs = g['pairs']
rank = lambda v: np.argsort(np.argsort(v)).astype(float)
def spear(P, m): return float(np.corrcoef(rank([p['x'][m] for p in P]), rank([p['y'][m] for p in P]))[0, 1])
def partial(P, m):
    Z = np.c_[np.ones(len(P)), [p['x']['off_sr'] for p in P], [p['y']['off_sr'] for p in P]]
    res = lambda v: v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]
    return float(np.corrcoef(res(np.array([p['x'][m] for p in P])), res(np.array([p['y'][m] for p in P])))[0, 1])
by = defaultdict(list)
for p in pairs: by[p['team']].append(p)
tm = sorted(by)
def boot(f, m):
    rng = np.random.default_rng(20261225); B = [f([p for i in rng.integers(0, len(tm), len(tm)) for p in by[tm[i]]], m) for _ in range(2000)]
    return [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
out = {'n_pairs': len(pairs)}
for m in ('fg_poe', 'ret_td'):
    out[m] = {'spearman': round(spear(pairs, m), 3), 'ci95_spearman': boot(spear, m),
              'partial_r_given_off_sr_both_seasons': round(partial(pairs, m), 3), 'ci95_partial': boot(partial, m)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
