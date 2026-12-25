"""C-20261225T2014Z-Q-036: out-of-sample value of the blue-chip gap added to the v8 replay gap. Train 2019-2020
(secondary 2019-2021), test 2022-2024, weeks 4-14, regular season. Preregistered in preregistration.md. Imports
C-20261225T0808Z-Q-034-S1/talent_gap.py's rows and talent function (not its output); name join corrected.
2025 never opened. Run from repo root: python3 -I research/autonomous/work/C-20261225T2014Z-Q-036/oos.py
"""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261225T0808Z-Q-034-S1/talent_gap.py'
code = src.read_text().split('\ndef analyse(rs):')[0]; assert "(HERE / 'talent_gap.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, fnd, blue4 = g['rows'], g['fnd'], g['blue4']
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'UL Monroe': 'ULM', 'Sam Houston': 'Sam Houston State'}
for (t, y), v in list(fnd.items()):
    for a, b in ALIAS.items():
        if t == b: fnd[(a, y)] = v
for r in rows:
    bh, ba = (blue4(r['home'], r['s']), blue4(r['away'], r['s'])) if r['s'] >= 2019 else (None, None)
    r['T'] = None if None in (bh, ba) else bh - ba
use = [r for r in rows if 4 <= r['w'] <= 14 and r['T'] is not None]
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
def fitm(tr, cols):
    X = np.array([[1.0] + [r[c] for c in cols] for r in tr]); y = np.array([r['margin'] for r in tr], float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; return b, float(np.std(y - X @ b, ddof=len(b)))
def pred(rs, b, cols): return np.array([[1.0] + [r[c] for c in cols] for r in rs]) @ b
def run(train_seasons):
    tr = [r for r in use if r['s'] in train_seasons]; te = [r for r in use if r['s'] in (2022, 2023, 2024) and r['margin'] != 0]
    b0, s0 = fitm(tr, ['gap']); b1, s1 = fitm(tr, ['gap', 'T'])
    y = np.array([r['margin'] for r in te], float); w = np.array([r['margin'] > 0 for r in te], float)
    p0, p1 = pred(te, b0, ['gap']), pred(te, b1, ['gap', 'T'])
    ae0, ae1 = np.abs(y - p0), np.abs(y - p1)
    q0 = np.array([Phi(v / s0) for v in p0]); q1 = np.array([Phi(v / s1) for v in p1]); br0, br1 = (q0 - w) ** 2, (q1 - w) ** 2
    blocks = defaultdict(list)
    for i, r in enumerate(te): blocks[(r['s'], r['w'])].append(i)
    bl = list(blocks.values()); rng = np.random.default_rng(20261225); D, DB = [], []
    for _ in range(2000):
        idx = [i for k in rng.integers(0, len(bl), len(bl)) for i in bl[k]]; D.append(ae1[idx].mean() - ae0[idx].mean()); DB.append(br1[idx].mean() - br0[idx].mean())
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    pn = [i for i, r in enumerate(te) if r['hc'] != r['ac'] and r['hp'] != r['ap']]
    return {'train_seasons': list(train_seasons), 'n_train': len(tr), 'n_test': len(te), 'M0': {'a': round(float(b0[0]), 3), 'b_gap': round(float(b0[1]), 3), 'resid_sd': round(s0, 2)},
            'M1': {'a': round(float(b1[0]), 3), 'b_gap': round(float(b1[1]), 3), 'c_T_per_10pp': round(float(b1[2]) * 10, 3), 'resid_sd': round(s1, 2)},
            'MAE0': round(float(ae0.mean()), 3), 'MAE1': round(float(ae1.mean()), 3), 'dMAE': round(float(ae1.mean() - ae0.mean()), 4), 'ci95_dMAE': ci(D),
            'Brier0': round(float(br0.mean()), 4), 'Brier1': round(float(br1.mean()), 4), 'dBrier': round(float(br1.mean() - br0.mean()), 4), 'ci95_dBrier': ci(DB),
            'power_nonpower_test': {'n': len(pn), 'dMAE': round(float(ae1[pn].mean() - ae0[pn].mean()), 3) if pn else None}}
prim = run((2019, 2020)); lo, hi = prim['ci95_dMAE']
out = {'primary_train_2019_2020': prim, 'preregistered_verdict': 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive',
       'secondary_train_2019_2021': run((2019, 2020, 2021)), 'aliases': ALIAS}
(HERE / 'oos.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
