"""C-20261228T0412Z-Q-044: predictability of FBS-vs-FBS regular-season results, weeks 5-14, per season, in the
C-20261223T1608Z-Q-025-S1 replay run without a prior for every season (like-for-like with 2026). Preregistered in
preregistration.md. 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
S = list(range(2016, 2025)) + [2026]
def run(s, with_prior):
    G = games(s); prior = {t: 0.6 * v for t, v in ridge(games(s - 1), {}, 1.0)[0].items()} if with_prior else {}
    P = []
    for w in sorted({x['week'] for x in G}):
        if not (5 <= w <= 14): continue
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, prior, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            m = h * x['hfa'] + r.get(x['home'], prior.get(x['home'], 0)) - r.get(x['away'], prior.get(x['away'], 0))
            P.append({'w': w, 'p': Phi(m / 16), 'y': int(x['margin'] > 0), 'ae': abs(x['margin'] - m), 'am': abs(x['margin'])})
    return P
stat = lambda P: (float(np.mean([(q['p'] - q['y']) ** 2 for q in P])), float(np.mean([q['ae'] for q in P])))
nop = {s: run(s, False) for s in S}; wp = {s: run(s, True) for s in S if s != 2026}
by = {s: {'games': len(nop[s]), 'brier_no_prior': round(stat(nop[s])[0], 4), 'mae_no_prior': round(stat(nop[s])[1], 2),
          'mean_abs_margin': round(float(np.mean([q['am'] for q in nop[s]])), 2)} | ({'brier_with_prior': round(stat(wp[s])[0], 4), 'mae_with_prior': round(stat(wp[s])[1], 2)} if s in wp else {}) for s in S}
bl = defaultdict(list)
for q in nop[2026]: bl[q['w']].append(q)
bl = list(bl.values()); rng = np.random.default_rng(20261228); B = []
for _ in range(2000): B.append(stat([q for k in rng.integers(0, len(bl), len(bl)) for q in bl[k]]))
B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], 2.5)), 4), round(float(np.percentile(B[:, j], 97.5)), 4)]
def judge(key, cij):
    ref = [by[s][key] for s in S[:-1]]; lo, hi = min(ref), max(ref); v = by[2026][key]; c = ci(cij)
    return {'2026': v, 'ci95_2026': c, 'range_2016_2024': [lo, hi], 'verdict': 'supported' if (c[0] > hi or c[1] < lo) else 'contradicted' if lo <= v <= hi else 'inconclusive'}
out = {'by_season': by, 'primary_brier': judge('brier_no_prior', 0), 'secondary_mae': judge('mae_no_prior', 1)}
out['preregistered_verdict'] = out['primary_brier']['verdict']
(HERE / 'predictability.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
