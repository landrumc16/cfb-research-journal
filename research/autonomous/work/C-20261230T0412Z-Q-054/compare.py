"""C-20261230T0412Z-Q-054: out-of-sample gain from the blue-chip gap with frozen weeks 1-7 ratings vs weekly-updated
season-to-date ratings, same weeks 8-14 games; train 2019-2021, test 2022-2024. Preregistered in preregistration.md.
Imports games()/ridge()/blue4() via C-20261229T1215Z-Q-050/departures.py (not its output). 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20261230T0412Z-Q-054/compare.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T1215Z-Q-050/departures.py'
code = src.read_text().split('\npower = {}')[0]; assert "(HERE / 'departures.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, blue4 = g['games'], g['ridge'], g['blue4']
rows = []
for s in range(2019, 2025):
    G = games(s); rf, hf = ridge([x for x in G if x['week'] <= 7], {}, 1.0); wk = {}
    for w in range(8, 15):
        past = [x for x in G if x['week'] < w]; wk[w] = ridge(past, {}, 1.0, h_fixed=2.5 if not past else None)
    for x in G:
        w = x['week']
        if not (8 <= w <= 14) or x['margin'] == 0: continue
        rw, hw = wk[w]
        if not all(t in rf and t in rw for t in (x['home'], x['away'])): continue
        bh, ba = blue4(x['home'], s), blue4(x['away'], s)
        if bh is None or ba is None: continue
        rows.append({'s': s, 'w': w, 'y': x['margin'], 'T': bh - ba, 'f': hf * x['hfa'] + rf[x['home']] - rf[x['away']], 'k': hw * x['hfa'] + rw[x['home']] - rw[x['away']]})
def gain(tr, te, base):
    def fit(cols):
        X = np.array([[1.0] + [q[c] for c in cols] for q in tr]); return np.linalg.lstsq(X, np.array([q['y'] for q in tr], float), rcond=None)[0]
    b0, b1 = fit([base]), fit([base, 'T']); y = np.array([q['y'] for q in te], float)
    p0 = np.array([[1, q[base]] for q in te]) @ b0; p1 = np.array([[1, q[base], q['T']] for q in te]) @ b1
    return float(np.abs(y - p1).mean() - np.abs(y - p0).mean()), float(np.abs(y - p0).mean())
TR = [q for q in rows if q['s'] <= 2021]; TE = [q for q in rows if q['s'] >= 2022]
bt, be = defaultdict(list), defaultdict(list)
for q in TR: bt[(q['s'], q['w'])].append(q)
for q in TE: be[(q['s'], q['w'])].append(q)
kt, ke = list(bt), list(be); rng = np.random.default_rng(20261230); B = []
gf, maef = gain(TR, TE, 'f'); gw, maew = gain(TR, TE, 'k')
for _ in range(2000):
    a = [q for i in rng.integers(0, len(kt), len(kt)) for q in bt[kt[i]]]; b = [q for i in rng.integers(0, len(ke), len(ke)) for q in be[ke[i]]]
    x1, x2 = gain(a, b, 'f')[0], gain(a, b, 'k')[0]; B.append((x1, x2, x1 - x2))
B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], q)), 4) for q in (2.5, 97.5)]
out = {'n_train': len(TR), 'n_test': len(TE), 'MAE_frozen_base': round(maef, 3), 'MAE_weekly_base': round(maew, 3),
       'gain_frozen': round(gf, 4), 'ci95_gain_frozen': ci(0), 'gain_weekly': round(gw, 4), 'ci95_gain_weekly': ci(1),
       'Delta_frozen_minus_weekly': round(gf - gw, 4), 'ci95_Delta': ci(2)}
lo, hi = out['ci95_Delta']; out['preregistered_verdict'] = 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive'
(HERE / 'compare.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
