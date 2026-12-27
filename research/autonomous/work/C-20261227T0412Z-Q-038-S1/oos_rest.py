"""C-20261227T0412Z-Q-038-S1: out-of-sample value of rest difference or a bye indicator added to the v8 replay gap.
Train 2017-2020, test 2022-2024, weeks 4-14, regular season. Preregistered in preregistration.md. Imports
C-20261226T1212Z-Q-038/rest.py's rows and rest values (not its output). 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261227T0412Z-Q-038-S1/oos_rest.py
"""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261226T1212Z-Q-038/rest.py'
code = src.read_text().split('\ndef analyse(rs):')[0]; assert "(HERE / 'rest.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows = [dict(r) for r in g['rows'] if 4 <= r['w'] <= 14 and r['rh'] is not None and r['ra'] is not None]
for r in rows:
    r['R'] = max(-14, min(14, r['rh'] - r['ra'])); r['BYE'] = int(r['rh'] >= 13) - int(r['ra'] >= 13)
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
TR = [r for r in rows if 2017 <= r['s'] <= 2020]; TE = [r for r in rows if 2022 <= r['s'] <= 2024 and r['margin'] != 0]
def fit(tr, cols):
    X = np.array([[1.0] + [r[c] for c in cols] for r in tr]); y = np.array([r['margin'] for r in tr], float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; return b, float(np.std(y - X @ b, ddof=len(b)))
def evaluate(tr, te, add):
    b0, s0 = fit(tr, ['gap']); b1, s1 = fit(tr, ['gap', add])
    X0 = np.array([[1.0, r['gap']] for r in te]); X1 = np.array([[1.0, r['gap'], r[add]] for r in te]); y = np.array([r['margin'] for r in te], float); w = (y > 0).astype(float)
    p0, p1 = X0 @ b0, X1 @ b1
    q0 = np.array([Phi(v / s0) for v in p0]); q1 = np.array([Phi(v / s1) for v in p1])
    return float(np.abs(y - p1).mean() - np.abs(y - p0).mean()), float(((q1 - w) ** 2).mean() - ((q0 - w) ** 2).mean()), float(b1[-1]), float(np.abs(y - p0).mean())
def blocks(rs):
    d = defaultdict(list)
    for r in rs: d[(r['s'], r['w'])].append(r)
    return list(d.values())
def block(add):
    dm, db, c, mae0 = evaluate(TR, TE, add); btr, bte = blocks(TR), blocks(TE); rng = np.random.default_rng(20261227); B = []
    for _ in range(2000):
        a = [r for k in rng.integers(0, len(btr), len(btr)) for r in btr[k]]; b = [r for k in rng.integers(0, len(bte), len(bte)) for r in bte[k]]
        B.append(evaluate(a, b, add)[:2])
    B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], q)), 4) for q in (2.5, 97.5)]
    return {'n_train': len(TR), 'n_test': len(TE), 'MAE_base': round(mae0, 3), 'dMAE': round(dm, 4), 'joint_ci95_dMAE': ci(0), 'dBrier': round(db, 4), 'joint_ci95_dBrier': ci(1), 'coef': round(c, 4)}
prim = block('R'); lo, hi = prim['joint_ci95_dMAE']
out = {'primary_rest_difference': prim | {'coef_per_7_days': round(prim['coef'] * 7, 3)}, 'preregistered_verdict': 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive',
       'secondary_bye_indicator': block('BYE')}
(HERE / 'oos_rest.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
