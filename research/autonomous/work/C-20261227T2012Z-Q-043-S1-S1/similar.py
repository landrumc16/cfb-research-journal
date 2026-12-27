"""C-20261227T2012Z-Q-043-S1-S1: non-conference home edge among similar-strength games (leave-this-game-out ratings,
|rating difference| < 10), per regular season 2016-2024 and 2026. Preregistered in preregistration.md. Imports games()
from C-20261223T1608Z-Q-025-S1/replay.py and the split-home ridge from C-20261227T1212Z-Q-043-S1/conf_hfa.py (not their
outputs). 2025 never loaded. Run from repo root: python3 -I research/autonomous/work/C-20261227T2012Z-Q-043-S1-S1/similar.py
"""
import gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261227T1212Z-Q-043-S1/conf_hfa.py'
code = src.read_text().split('\npt = {s: fit(data[s]) for s in S}')[0]; assert "(HERE / 'conf_hfa.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
data, S = g['data'], g['S']
def ratings(G, lam):
    teams = sorted({x['home'] for x in G} | {x['away'] for x in G}); ix = {t: i for i, t in enumerate(teams)}; n = len(teams)
    X = np.zeros((len(G) + n, n + 2)); y = np.zeros(len(G) + n)
    for k, x in enumerate(G):
        X[k, ix[x['home']]] = 1; X[k, ix[x['away']]] = -1; X[k, n] = x['hfa'] * x['conf']; X[k, n + 1] = x['hfa'] * (1 - x['conf']); y[k] = x['margin']
    for t in teams: X[len(G) + ix[t], ix[t]] = np.sqrt(lam)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; return {t: b[ix[t]] for t in teams}
def season(s, lam):
    G = data[s]; vals = []
    for k, x in enumerate(G):
        if x['conf'] or not x['hfa']: continue
        R = ratings(G[:k] + G[k + 1:], lam)
        if x['home'] not in R or x['away'] not in R: continue
        d = R[x['home']] - R[x['away']]
        if abs(d) < 10: vals.append(x['margin'] - d)
    v = np.array(vals); rng = np.random.default_rng(20261227); B = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    return {'n': len(v), 'h_sim': round(float(v.mean()), 2), 'ci95': [round(float(np.percentile(B, 2.5)), 2), round(float(np.percentile(B, 97.5)), 2)]}
out = {}
for lam in (1.0, 0.01):
    by = {s: season(s, lam) for s in S}; ref = [by[s]['h_sim'] for s in S[:-1]]
    out[f'penalty_{lam}'] = {'by_season': by, 'range_2016_2024': [min(ref), max(ref)], 'mean_2016_2024': round(float(np.mean(ref)), 2)}
P = out['penalty_1.0']; v = P['by_season'][2026]; lo, hi = P['range_2016_2024']
out['preregistered_verdict'] = 'supported' if (lo <= v['h_sim'] <= hi and v['h_sim'] < 7.21) else 'contradicted' if v['ci95'][0] > hi else 'inconclusive'
(HERE / 'similar.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
