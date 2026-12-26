"""Independent review checks for C-20261225T2014Z-Q-036 (not part of the finding).
1. Joint bootstrap: resample (season, week) blocks of BOTH training (2019-2020) and test (2022-2024) games and refit
   the models each rep, so the interval includes uncertainty in the fitted talent coefficient.
2. Per-test-season dMAE, and the change in squared error (RMSE) as an alternative loss.
2,000 reps, seed 20261226. Uses oos.py's rows, alias fix and model functions (not its output).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261225T2014Z-Q-036/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261225T2014Z-Q-036/oos.py'
code = src.read_text().split('\ndef run(train_seasons):')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
use, fitm, pred = g['use'], g['fitm'], g['pred']
tr = [r for r in use if r['s'] in (2019, 2020)]; te = [r for r in use if r['s'] in (2022, 2023, 2024) and r['margin'] != 0]
def blocks(rs):
    d = defaultdict(list)
    for r in rs: d[(r['s'], r['w'])].append(r)
    return list(d.values())
def stats(trs, tes):
    b0, _ = fitm(trs, ['gap']); b1, _ = fitm(trs, ['gap', 'T']); y = np.array([r['margin'] for r in tes], float)
    e0, e1 = y - pred(tes, b0, ['gap']), y - pred(tes, b1, ['gap', 'T'])
    return float(np.abs(e1).mean() - np.abs(e0).mean()), float(np.sqrt((e1 ** 2).mean()) - np.sqrt((e0 ** 2).mean())), float(b1[2] * 10)
base = stats(tr, te); btr, bte = blocks(tr), blocks(te); rng = np.random.default_rng(20261226); B = []
for _ in range(2000):
    a = [r for k in rng.integers(0, len(btr), len(btr)) for r in btr[k]]; b = [r for k in rng.integers(0, len(bte), len(bte)) for r in bte[k]]
    B.append(stats(a, b))
B = np.array(B); ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
out = {'n_train': len(tr), 'n_test': len(te), 'dMAE': round(base[0], 4), 'joint_ci95_dMAE': ci(B[:, 0]),
       'dRMSE': round(base[1], 4), 'joint_ci95_dRMSE': ci(B[:, 1]), 'talent_coef_per_10pp': round(base[2], 3), 'joint_ci95_talent_coef': ci(B[:, 2]),
       'per_test_season_dMAE': {s: round(stats(tr, [r for r in te if r['s'] == s])[0], 4) for s in (2022, 2023, 2024)}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
