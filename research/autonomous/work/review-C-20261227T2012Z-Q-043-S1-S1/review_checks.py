"""Independent review checks for C-20261227T2012Z-Q-043-S1-S1 (not part of the finding).
For the same similar-strength non-conference home games (leave-this-game-out rating difference under 10, penalty
1.0; the finding's data and ratings function), report per season the median and 10% trimmed mean of margin minus
rating difference, and the home win rate, to test whether the 2026 value depends on a few large margins.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261227T2012Z-Q-043-S1-S1/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261227T2012Z-Q-043-S1-S1/similar.py'
code = src.read_text().split('\ndef season(s, lam):')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
data, S, ratings = g['data'], g['S'], g['ratings']
def vals(s):
    G = data[s]; out = []
    for k, x in enumerate(G):
        if x['conf'] or not x['hfa']: continue
        R = ratings(G[:k] + G[k + 1:], 1.0)
        if x['home'] not in R or x['away'] not in R: continue
        d = R[x['home']] - R[x['away']]
        if abs(d) < 10: out.append((x['margin'] - d, x['margin'] > 0))
    return out
def trim(v, p=0.1):
    v = np.sort(v); k = int(len(v) * p); return float(v[k:len(v) - k].mean())
res = {}
for s in S:
    V = vals(s); a = np.array([x for x, _ in V])
    res[s] = {'n': len(a), 'mean': round(float(a.mean()), 2), 'median': round(float(np.median(a)), 2), 'trimmed_mean_10pct': round(trim(a), 2), 'home_win_rate': round(float(np.mean([w for _, w in V])), 3)}
(HERE / 'review_checks.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res))
