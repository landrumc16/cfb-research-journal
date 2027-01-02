"""C-20270102T1608Z-Q-070: Murphy decomposition (ten bins) of the weeks 5-14 no-prior replay Brier and per-season refit of
the probability scale, FBS-vs-FBS regular seasons 2016-2024 and 2026. Preregistered in preregistration.md. Replay as in
C-20270101T2007Z-Q-066/links.py. 2025 never loaded. No team names written.
Run from repo root: python3 -I research/autonomous/work/C-20270102T1608Z-Q-070/murphy.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
S = list(range(2016, 2025)) + [2026]; REF = [s for s in S if s not in (2020, 2026)]
def replay(s):
    assert s != 2025
    G = games(s); M, Y = [], []
    for w in range(5, 15):
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            M.append(h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)); Y.append(int(x['margin'] > 0))
    return np.array(M), np.array(Y, float)
P = np.vectorize(Phi)
def murphy(p, y):
    n = len(y); ob = y.mean(); k = np.minimum((p * 10).astype(int), 9); rel = res = w = 0.0
    for b in range(10):
        i = k == b
        if not i.any(): continue
        nb, pb, ob_b = i.sum(), p[i].mean(), y[i].mean()
        rel += nb * (pb - ob_b) ** 2; res += nb * (ob_b - ob) ** 2
        w += np.sum((p[i] - pb) ** 2) - 2 * np.sum((p[i] - pb) * (y[i] - ob_b))  # within-bin term: Brier = REL - RES + UNC + W
    return {'brier': float(np.mean((p - y) ** 2)), 'REL': rel / n, 'RES': res / n, 'UNC': ob * (1 - ob), 'W': w / n}
grid = np.arange(8, 40.001, 0.25); by = {}
for s in S:
    m, y = replay(s); d = murphy(P(m / 16), y)
    assert abs(d['brier'] - (d['REL'] - d['RES'] + d['UNC'] + d['W'])) < 1e-9
    bs = [float(np.mean((P(m / q) - y) ** 2)) for q in grid]; j = int(np.argmin(bs))
    by[s] = {k: round(v, 5) for k, v in d.items()} | {'games': len(y), 'sigma_fit': float(grid[j]), 'brier_refit': round(bs[j], 5)}
mean = lambda k: float(np.mean([by[s][k] for s in REF]))
dB = by[2026]['brier'] - mean('brier'); dREL = by[2026]['REL'] - mean('REL'); dRES = mean('RES') - by[2026]['RES']
dUNC = by[2026]['UNC'] - mean('UNC'); dW = by[2026]['W'] - mean('W')
relmax = max(by[s]['REL'] for s in REF)
verdict = 'supported' if dREL > 0.5 * dB and by[2026]['REL'] > relmax else 'contradicted' if dREL <= 0.25 * dB else 'inconclusive'
rk = lambda k: sorted(S, key=lambda s: -by[s][k]).index(2026) + 1
out = {'by_season': by, 'dB': round(dB, 5), 'dREL': round(dREL, 5), 'dRES_worse': round(dRES, 5), 'dUNC': round(dUNC, 5), 'dW': round(dW, 5),
       'dREL_share_of_dB': round(dREL / dB, 4), 'dRES_share_of_dB': round(dRES / dB, 4), 'dUNC_share_of_dB': round(dUNC / dB, 4),
       'REL_max_ref': round(relmax, 5), 'rank_2026_worst_brier_of_10': rk('brier'), 'rank_2026_worst_brier_refit_of_10': rk('brier_refit'),
       'rank_2026_worst_REL_of_10': rk('REL'), 'rank_2026_lowest_RES_of_10': sorted(S, key=lambda s: by[s]['RES']).index(2026) + 1,
       'preregistered_verdict': verdict}
(HERE / 'murphy.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, by[s])
