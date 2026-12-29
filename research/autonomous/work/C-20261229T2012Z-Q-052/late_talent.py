"""C-20261229T2012Z-Q-052: out-of-sample value of the blue-chip gap added to weeks 1-7 ridge ratings for weeks 8-14
FBS-vs-FBS margins; train 2019-2021, test 2022-2024, regular season. Preregistered in preregistration.md. Imports
games()/ridge() from C-20261223T1608Z-Q-025-S1/replay.py and blue4() from C-20261229T1215Z-Q-050/departures.py (not
their outputs). 2025 never loaded. Run from repo root: python3 -I research/autonomous/work/C-20261229T2012Z-Q-052/late_talent.py
"""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T1215Z-Q-050/departures.py'
code = src.read_text().split('\npower = {}')[0]; assert "(HERE / 'departures.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, blue4 = g['games'], g['ridge'], g['blue4']
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
rows, drops = [], defaultdict(int)
for s in range(2019, 2025):
    G = games(s); A = [x for x in G if x['week'] <= 7]; r, h = ridge(A, {}, 1.0)
    for x in G:
        if not (8 <= x['week'] <= 14) or x['margin'] == 0: continue
        if x['home'] not in r or x['away'] not in r: drops['unrated'] += 1; continue
        bh, ba = blue4(x['home'], s), blue4(x['away'], s)
        if bh is None or ba is None: drops['no_blue4'] += 1; continue
        rows.append({'s': s, 'w': x['week'], 'm0': h * x['hfa'] + r[x['home']] - r[x['away']], 'T': bh - ba, 'y': x['margin']})
def fit(tr, cols):
    X = np.array([[1.0] + [q[c] for c in cols] for q in tr]); y = np.array([q['y'] for q in tr], float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; return b, float(np.std(y - X @ b, ddof=len(b)))
def evaluate(tr, te):
    b0, s0 = fit(tr, ['m0']); b1, s1 = fit(tr, ['m0', 'T']); y = np.array([q['y'] for q in te], float); w = (y > 0).astype(float)
    p0 = np.array([[1, q['m0']] for q in te]) @ b0; p1 = np.array([[1, q['m0'], q['T']] for q in te]) @ b1
    q0 = np.array([Phi(v / s0) for v in p0]); q1 = np.array([Phi(v / s1) for v in p1])
    return float(np.abs(y - p1).mean() - np.abs(y - p0).mean()), float(((q1 - w) ** 2).mean() - ((q0 - w) ** 2).mean()), float(b1[2] * 10), float(np.abs(y - p0).mean())
blocks = lambda rs: list({(q['s'], q['w']): None for q in rs}.keys())
TR = [q for q in rows if q['s'] <= 2021]; TE = [q for q in rows if q['s'] >= 2022]
bt = defaultdict(list); be = defaultdict(list)
for q in TR: bt[(q['s'], q['w'])].append(q)
for q in TE: be[(q['s'], q['w'])].append(q)
kt, ke = list(bt), list(be); dm, db, c, mae0 = evaluate(TR, TE); rng = np.random.default_rng(20261229); B = []
for _ in range(2000):
    a = [q for i in rng.integers(0, len(kt), len(kt)) for q in bt[kt[i]]]; b = [q for i in rng.integers(0, len(ke), len(ke)) for q in be[ke[i]]]
    B.append(evaluate(a, b)[:2])
B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], q)), 4) for q in (2.5, 97.5)]
out = {'n_train': len(TR), 'n_test': len(TE), 'drops': dict(drops), 'MAE_base': round(mae0, 3), 'dMAE': round(dm, 4), 'joint_ci95_dMAE': ci(0),
       'dBrier': round(db, 4), 'joint_ci95_dBrier': ci(1), 'c_T_per_10pp': round(c, 3), 'comparison_Q036S1_weeks_4_6_dMAE': -0.0981}
lo, hi = out['joint_ci95_dMAE']; out['preregistered_verdict'] = 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive'
(HERE / 'late_talent.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
