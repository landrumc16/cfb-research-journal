"""Independent review checks for C-20261226T0414Z-Q-036-S1 (not part of the finding).
1. Joint bootstrap: resample (season, week) blocks of the 2019-2021 training games and of the 2022-2024 test games,
   refit M0 and M1 each rep, and recompute Delta = dMAE(weeks 4-6) - dMAE(weeks 7-14).
2. Delta by test season.
2,000 reps, seed 20261227. Uses oos.py's rows (alias fix) and model functions, not its output.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261226T0414Z-Q-036-S1/review_checks.py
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
tr = [r for r in use if r['s'] in (2019, 2020, 2021)]; te = [r for r in use if r['s'] in (2022, 2023, 2024) and r['margin'] != 0]
def delta(trs, tes):
    b0, _ = fitm(trs, ['gap']); b1, _ = fitm(trs, ['gap', 'T'])
    def dm(S):
        if not S: return None
        y = np.array([r['margin'] for r in S], float)
        return float(np.abs(y - pred(S, b1, ['gap', 'T'])).mean() - np.abs(y - pred(S, b0, ['gap'])).mean())
    e, l = dm([r for r in tes if r['w'] <= 6]), dm([r for r in tes if r['w'] >= 7])
    return None if e is None or l is None else (e - l, e, l)
def blocks(rs):
    d = defaultdict(list)
    for r in rs: d[(r['s'], r['w'])].append(r)
    return list(d.values())
base = delta(tr, te); btr, bte = blocks(tr), blocks(te); rng = np.random.default_rng(20261227); B = []
for _ in range(2000):
    a = [r for k in rng.integers(0, len(btr), len(btr)) for r in btr[k]]; b = [r for k in rng.integers(0, len(bte), len(bte)) for r in bte[k]]
    d = delta(a, b)
    if d: B.append(d)
B = np.array(B); ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
out = {'n_train': len(tr), 'n_test': len(te), 'Delta': round(base[0], 4), 'joint_ci95_Delta': ci(B[:, 0]),
       'dMAE_w4_6': round(base[1], 4), 'joint_ci95_w4_6': ci(B[:, 1]), 'dMAE_w7_14': round(base[2], 4), 'joint_ci95_w7_14': ci(B[:, 2]),
       'per_test_season_Delta': {s: round(delta(tr, [r for r in te if r['s'] == s])[0], 4) for s in (2022, 2023, 2024)}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
