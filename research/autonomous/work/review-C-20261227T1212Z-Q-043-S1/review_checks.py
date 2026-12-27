"""Independent review check for C-20261227T1212Z-Q-043-S1 (not part of the finding).
Penalty sensitivity: refit the finding's two-home-term model per season with the rating penalty weight sqrt(lambda)
for lambda = 0.01 (almost unpenalised), 1.0 (finding) and 10, to see whether the 2026 non-conference home edge depends
on rating shrinkage. Uses the finding's data construction (games() and conference tags), not its output.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261227T1212Z-Q-043-S1/review_checks.py
"""
import json, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261227T1212Z-Q-043-S1/conf_hfa.py'
code = src.read_text().split('\npt = {s: fit(data[s]) for s in S}')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
data, S = g['data'], g['S']
def fit(G, lam):
    teams = sorted({x['home'] for x in G} | {x['away'] for x in G}); ix = {t: i for i, t in enumerate(teams)}; n = len(teams)
    X = np.zeros((len(G) + n, n + 2)); y = np.zeros(len(G) + n)
    for k, x in enumerate(G):
        X[k, ix[x['home']]] = 1; X[k, ix[x['away']]] = -1; X[k, n] = x['hfa'] * x['conf']; X[k, n + 1] = x['hfa'] * (1 - x['conf']); y[k] = x['margin']
    for t in teams: X[len(G) + ix[t], ix[t]] = math.sqrt(lam)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; return round(float(b[n]), 2), round(float(b[n + 1]), 2)
out = {f'lambda_{lam}': {s: dict(zip(('conf', 'nonconf'), fit(data[s], lam))) for s in S} for lam in (0.01, 1.0, 10.0)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out))
