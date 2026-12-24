"""C-20261224T0808Z-Q-025-S1-S1: does the replay's early-season advantage (with a prior) survive restriction to
competitive games? Reuses replay.py's functions from C-20261223T1608Z-Q-025-S1 (not its output). Independent replay,
NOT the production model. 2016-2024 regular season FBS vs FBS; 2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261224T0808Z-Q-025-S1-S1/difficulty.py
"""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]
assert 'write_text' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
preds = []
for s in range(2016, 2025):
    G = games(s)
    prior = {t: 0.6 * v for t, v in ridge(games(s - 1), {}, 1.0)[0].items()}
    hr, hh = ridge(G, {}, 1.0)
    for w in sorted({x['week'] for x in G}):
        if w > 14: continue
        past = [x for x in G if x['week'] < w]
        r, h = ridge(past, prior, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            m = h * x['hfa'] + r.get(x['home'], prior.get(x['home'], 0)) - r.get(x['away'], prior.get(x['away'], 0))
            hm = hh * x['hfa'] + hr[x['home']] - hr[x['away']]
            preds.append({'season': s, 'week': w, 'p': Phi(m / 16), 'y': int(x['margin'] > 0), 'm': m, 'hm': hm})
brier = lambda P: float(np.mean([(q['p'] - q['y']) ** 2 for q in P]))
def slope(P):
    cl = lambda p: min(max(p, 1e-6), 1 - 1e-6)
    x = np.array([math.log(cl(q['p']) / (1 - cl(q['p']))) for q in P]); y = np.array([q['y'] for q in P], float)
    X = np.c_[np.ones(len(x)), x]; b = np.zeros(2)
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b)); b = b + np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]), X.T @ (y - p))
    return float(b[1])
def compare(P, with_slope=False):
    E = [q for q in P if q['week'] <= 4]; L = [q for q in P if q['week'] >= 5]
    def blocks(Q):
        d = defaultdict(list)
        for q in Q: d[(q['season'], q['week'])].append(q)
        return list(d.values())
    be, bl = blocks(E), blocks(L); rng = np.random.default_rng(20261224); B = []
    for _ in range(2000):
        e = [q for i in rng.integers(0, len(be), len(be)) for q in be[i]]; l = [q for i in rng.integers(0, len(bl), len(bl)) for q in bl[i]]
        B.append(brier(e) - brier(l))
    out = {'n_early': len(E), 'n_late': len(L), 'brier_early': round(brier(E), 4), 'brier_late': round(brier(L), 4),
           'dB': round(brier(E) - brier(L), 4), 'ci95_dB': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]}
    if with_slope: out |= {'slope_early': round(slope(E), 3), 'slope_late': round(slope(L), 3)}
    return out
prim = compare([q for q in preds if abs(q['hm']) < 14], True); lo, hi = prim['ci95_dB']
verdict = 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive'
bands = {}
for a, b in ((0, 7), (7, 14), (14, 21), (21, 999)):
    P = [q for q in preds if a <= abs(q['hm']) < b]; bands[f'{a}-{b if b < 999 else "+"}'] = compare(P)
E = [q for q in preds if q['week'] <= 4]; L = [q for q in preds if q['week'] >= 5]
share = {k: {'early': round(sum(a <= abs(q['hm']) < b for q in E) / len(E), 3), 'late': round(sum(a <= abs(q['hm']) < b for q in L) / len(L), 3)}
         for k, (a, b) in {'0-7': (0, 7), '7-14': (7, 14), '14-21': (14, 21), '21+': (21, 999)}.items()}
out = {'label': 'independent replay, NOT the production model', 'n_games': len(preds),
       'raw_check': compare(preds), 'primary_hindsight_abs_lt_14': prim, 'preregistered_verdict': verdict,
       'secondary': {'bands_hindsight_abs_margin': bands, 'band_shares': share,
                     'replay_own_abs_pred_lt_14': compare([q for q in preds if abs(q['m']) < 14])}}
(HERE / 'difficulty.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
