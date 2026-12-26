"""C-20261226T0414Z-Q-036-S1: does the talent term (Q-036 setup, trained 2019-2021) reduce out-of-sample margin error
more in weeks 4-6 than weeks 7-14 of 2022-2024? Preregistered in preregistration.md. Imports Q-036's oos.py rows and
model functions (not its output). Regular season; 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261226T0414Z-Q-036-S1/weeks.py
"""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261225T2014Z-Q-036/oos.py'
code = src.read_text().split('\ndef run(train_seasons):')[0]; assert "(HERE / 'oos.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
use, fitm, pred, Phi = g['use'], g['fitm'], g['pred'], g['Phi']
tr = [r for r in use if r['s'] in (2019, 2020, 2021)]
b0, s0 = fitm(tr, ['gap']); b1, s1 = fitm(tr, ['gap', 'T'])
def errs(te):
    y = np.array([r['margin'] for r in te], float); w = np.array([r['margin'] > 0 for r in te], float)
    p0, p1 = pred(te, b0, ['gap']), pred(te, b1, ['gap', 'T'])
    q0 = np.array([Phi(v / s0) for v in p0]); q1 = np.array([Phi(v / s1) for v in p1])
    return np.abs(y - p1) - np.abs(y - p0), (q1 - w) ** 2 - (q0 - w) ** 2
groups = {'4_6': (4, 6), '7_14': (7, 14)}
data = {}
for k, (lo, hi) in groups.items():
    te = [r for r in use if r['s'] in (2022, 2023, 2024) and lo <= r['w'] <= hi and r['margin'] != 0]
    da, db = errs(te); bl = defaultdict(list)
    for i, r in enumerate(te): bl[(r['s'], r['w'])].append(i)
    data[k] = (da, db, list(bl.values()))
rng = np.random.default_rng(20261226); B = defaultdict(list)
for _ in range(2000):
    m = {}
    for k, (da, db, bl) in data.items():
        idx = [i for j in rng.integers(0, len(bl), len(bl)) for i in bl[j]]; m[k] = (da[idx].mean(), db[idx].mean())
        B[f'dMAE_{k}'].append(m[k][0]); B[f'dBrier_{k}'].append(m[k][1])
    B['Delta_MAE'].append(m['4_6'][0] - m['7_14'][0]); B['Delta_Brier'].append(m['4_6'][1] - m['7_14'][1])
ci = {k: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)] for k, v in B.items()}
pt = {f'dMAE_{k}': round(float(v[0].mean()), 4) for k, v in data.items()} | {f'dBrier_{k}': round(float(v[1].mean()), 4) for k, v in data.items()}
pt['Delta_MAE'] = round(pt['dMAE_4_6'] - pt['dMAE_7_14'], 4); pt['Delta_Brier'] = round(pt['dBrier_4_6'] - pt['dBrier_7_14'], 4)
lo, hi = ci['Delta_MAE']
out = {'n_train': len(tr), 'n_test': {k: len(v[0]) for k, v in data.items()}, 'c_T_per_10pp': round(float(b1[2]) * 10, 3),
       'point': pt, 'ci95': ci, 'preregistered_verdict': 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive'}
(HERE / 'weeks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
