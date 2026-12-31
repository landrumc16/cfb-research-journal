"""C-20261231T1608Z-Q-061: combined fixed home edge + blue-chip gap on weekly-updated ridge ratings, weeks 8-14, train
2019-2021, test 2022-2024. Rows from C-20261230T0412Z-Q-054/compare.py (patched only to keep hw, dk, site).
2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261231T1608Z-Q-061/combined.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261230T0412Z-Q-054/compare.py'
code = src.read_text().split('\ndef gain(tr, te, base):')[0]
old = "'k': hw * x['hfa'] + rw[x['home']] - rw[x['away']]})"; assert old in code
code = code.replace(old, "'k': hw * x['hfa'] + rw[x['home']] - rw[x['away']], 'hw': hw, 'dk': rw[x['home']] - rw[x['away']], 'hfa': x['hfa']})", 1)
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, games, ridge = g['rows'], g['games'], g['ridge']
full = {s: float(ridge(games(s), {}, 1.0)[1]) for s in range(2016, 2025)}
for q in rows:
    H0 = float(np.mean([full[t] for t in range(2016, q['s'])])); q['kH'] = H0 * q['hfa'] + q['dk']; q['H0'] = H0
MODELS = {'A': ['k'], 'H': ['kH'], 'T': ['k', 'T'], 'HT': ['kH', 'T']}
def fit_eval(tr, te):
    res = {}
    for name, cols in MODELS.items():
        X = np.array([[1.0] + [q[c] for c in cols] for q in tr]); b = np.linalg.lstsq(X, np.array([q['y'] for q in tr], float), rcond=None)[0]
        p = np.array([[1.0] + [q[c] for c in cols] for q in te]) @ b
        res[name] = (float(np.mean(np.abs(np.array([q['y'] for q in te]) - p))), float(b[-1]) if 'T' in cols else None)
    return res
TR = [q for q in rows if q['s'] <= 2021]; TE = [q for q in rows if q['s'] >= 2022]
base = fit_eval(TR, TE); best = 'H' if base['H'][0] <= base['T'][0] else 'T'
def blocks(Q):
    b = defaultdict(list)
    for q in Q: b[(q['s'], q['w'])].append(q)
    return list(b.values())
btr, bte = blocks(TR), blocks(TE); rng = np.random.default_rng(20261231); D = []; G = defaultdict(list)
for _ in range(2000):
    a = [q for k in rng.integers(0, len(btr), len(btr)) for q in btr[k]]; b = [q for k in rng.integers(0, len(bte), len(bte)) for q in bte[k]]
    r = fit_eval(a, b); D.append(r['HT'][0] - r[best][0])
    for m in ('H', 'T', 'HT'): G[m].append(r[m][0] - r['A'][0])
ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
delta = base['HT'][0] - base[best][0]
out = {'n_train': len(TR), 'n_test': len(TE), 'test_MAE': {m: round(v[0], 4) for m, v in base.items()},
       'gain_vs_A': {m: {'gain': round(base[m][0] - base['A'][0], 4), 'joint_ci95': ci(G[m])} for m in ('H', 'T', 'HT')},
       'talent_coef_per_10pp': {m: round(base[m][1] * 10, 3) for m in ('T', 'HT')},
       'best_single': best, 'Delta_HT_minus_best_single': round(delta, 4), 'joint_ci95_Delta': ci(D),
       'preregistered_verdict': 'supported' if ci(D)[1] < 0 else 'contradicted' if ci(D)[0] > 0 else 'inconclusive',
       'H0_by_test_season': {s: round(float(np.mean([full[t] for t in range(2016, s)])), 3) for s in (2022, 2023, 2024)}}
(HERE / 'combined.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
