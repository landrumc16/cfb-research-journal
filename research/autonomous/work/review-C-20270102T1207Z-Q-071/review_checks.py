"""Desk A review checks for C-20270102T1207Z-Q-071: (1) T10 against a normal null of the same size (is any season's
concentration unusual?); (2) whether the count of teams with |d| > 1 follows from the season's correlation alone
(expected count if d is normal with variance 2(1 - r)); (3) T10 at penalty 3.0. Reuses movers.py's imports.
2025 never loaded. Run from repo root: python3 -I research/autonomous/work/review-C-20270102T1207Z-Q-071/review_checks.py
"""
import json, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20270101T1608Z-Q-065/early_info.py'
code = src.read_text().split('\nout = {}')[0]; assert "early_info.json" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
season, S = g['season'], g['S']
z = lambda v: (v - v.mean()) / v.std(ddof=1)
def t10(d):
    q = np.sort(d ** 2)[::-1]; k = math.ceil(0.1 * len(d)); return float(q[:k].sum() / q.sum())
Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
rng = np.random.default_rng(20270102); out = {}
for s in S:
    assert s != 2025
    _, (b, y) = season(s, 1.0); d = z(y) - z(b); n = len(d); r = float(np.corrcoef(b, y)[0, 1])
    null = [t10(rng.standard_normal(n)) for _ in range(2000)]
    sd = math.sqrt(2 * (1 - r)) if r < 1 else 1e-9
    exp_gt1 = n * 2 * (1 - Phi(1 / sd))
    _, (b3, y3) = season(s, 3.0); d3 = z(y3) - z(b3)
    out[s] = {'teams': n, 'T10': round(t10(d), 4), 'T10_null_median': round(float(np.median(null)), 4),
              'T10_null_pct_rank': round(float(np.mean(np.array(null) <= t10(d))), 4),
              'n_abs_gt1': int((abs(d) > 1).sum()), 'expected_gt1_from_r': round(exp_gt1, 1), 'T10_pen3': round(t10(d3), 4)}
ref3 = [out[s]['T10_pen3'] for s in S[:-1]]
summary = {'T10_pen3_2026': out[2026]['T10_pen3'], 'T10_pen3_range_2016_2024': [min(ref3), max(ref3)],
           'T10_pen3_median_2016_2024': round(float(np.median(ref3)), 4)}
(HERE / 'review_checks.json').write_text(json.dumps({'by_season': out, 'summary': summary}, indent=1) + '\n')
print(json.dumps(summary)); [print(s, v) for s, v in out.items()]
