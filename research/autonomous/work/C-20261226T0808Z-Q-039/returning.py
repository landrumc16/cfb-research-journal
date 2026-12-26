"""C-20261226T0808Z-Q-039: out-of-sample value of the returning-production difference added to the v8 replay gap,
weeks 4-6, trained 2019-2021, tested 2022-2024. Reuses C-20261225T2014Z-Q-036/oos.py's rows (alias-corrected) and
model functions. Regular season; 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261226T0808Z-Q-039/returning.py
"""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261225T2014Z-Q-036/oos.py'
code = src.read_text().split('\ndef run(train_seasons):')[0]
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
use, fitm, pred, Phi = g['use'], g['fitm'], g['pred'], g['Phi']
ret = {s: json.load(open(ROOT / f'data/knowledge/acquired/returning-{s}.json'))['data'] for s in range(2019, 2025)}
def rp(t, s):
    v = (ret[s].get(t) or {}).get('percentPPA'); return None if v is None else min(max(v, 0.0), 1.0)
drops = defaultdict(int); R = []
for r in use:
    a, b = rp(r['home'], r['s']), rp(r['away'], r['s'])
    if a is None or b is None: drops['no_percentPPA'] += 1; continue
    q = dict(r); q['R'] = 100 * (a - b); R.append(q)
def split(weeks_train):
    tr = [r for r in R if r['s'] in (2019, 2020, 2021) and r['w'] in weeks_train]
    te = [r for r in R if r['s'] in (2022, 2023, 2024) and 4 <= r['w'] <= 6 and r['margin'] != 0]
    return tr, te
def evaluate(tr, te, base_cols, add):
    b0, s0 = fitm(tr, base_cols); b1, s1 = fitm(tr, base_cols + [add]); y = np.array([r['margin'] for r in te], float); w = (y > 0).astype(float)
    p0, p1 = pred(te, b0, base_cols), pred(te, b1, base_cols + [add])
    dmae = float(np.abs(y - p1).mean() - np.abs(y - p0).mean())
    q0 = np.array([Phi(v / s0) for v in p0]); q1 = np.array([Phi(v / s1) for v in p1])
    return dmae, float(((q1 - w) ** 2).mean() - ((q0 - w) ** 2).mean()), float(b1[-1] * 10), float(np.abs(y - p0).mean())
def blocks(rs):
    d = defaultdict(list)
    for r in rs: d[(r['s'], r['w'])].append(r)
    return list(d.values())
def joint(tr, te, base_cols, add, seed=20261226):
    btr, bte = blocks(tr), blocks(te); rng = np.random.default_rng(seed); B = []
    for _ in range(2000):
        a = [r for k in rng.integers(0, len(btr), len(btr)) for r in btr[k]]; b = [r for k in rng.integers(0, len(bte), len(bte)) for r in bte[k]]
        B.append(evaluate(a, b, base_cols, add)[:2])
    B = np.array(B); return [[round(float(np.percentile(B[:, j], q)), 4) for q in (2.5, 97.5)] for j in (0, 1)]
def fixed(tr, te, base_cols, add, seed=20261226):
    b0, _ = fitm(tr, base_cols); b1, _ = fitm(tr, base_cols + [add]); y = np.array([r['margin'] for r in te], float)
    d = np.abs(y - pred(te, b1, base_cols + [add])) - np.abs(y - pred(te, b0, base_cols))
    idx = defaultdict(list)
    for i, r in enumerate(te): idx[(r['s'], r['w'])].append(i)
    bl = list(idx.values()); rng = np.random.default_rng(seed)
    B = [d[[i for k in rng.integers(0, len(bl), len(bl)) for i in bl[k]]].mean() for _ in range(2000)]
    return [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
def block(weeks_train, base_cols, add, with_joint=True):
    tr, te = split(weeks_train); dm, db, c, mae0 = evaluate(tr, te, base_cols, add)
    out = {'n_train': len(tr), 'n_test': len(te), 'MAE_base': round(mae0, 3), 'dMAE': round(dm, 4), 'dBrier': round(db, 4), 'coef_added_per_10pp': round(c, 3),
           'fixed_fit_ci95_dMAE': fixed(tr, te, base_cols, add)}
    if with_joint:
        j = joint(tr, te, base_cols, add); out |= {'joint_ci95_dMAE': j[0], 'joint_ci95_dBrier': j[1]}
    return out
prim = block((4, 5, 6), ['gap'], 'R'); lo, hi = prim['joint_ci95_dMAE']
out = {'drops': dict(drops), 'primary_train_w4_6': prim, 'preregistered_verdict': 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive',
       'secondary': {'train_weeks_4_14': block(tuple(range(4, 15)), ['gap'], 'R'),
                     'M2_gap_T_plus_R_vs_gap_T': block((4, 5, 6), ['gap', 'T'], 'R')}}
(HERE / 'returning.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
