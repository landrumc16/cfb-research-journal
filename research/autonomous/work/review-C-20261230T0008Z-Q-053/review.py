"""Independent review of C-20261230T0008Z-Q-053 (desk B, 2026-12-30). Imports the same functions (games, ridge, status
via C-20261229T0808Z-Q-049-S1/late_departure.py; not its output). Contrary check of the shrinkage model: instead of
the split-half reliability factor, calibrate weeks 10-14 margins on the weeks 1-9 rating difference by OLS within each
season (slope b, intercept with home term), compare b with the reliability factor, and recompute the eligible group's
pooled residual. Also an out-of-season version: b estimated on the other seasons (leave-one-season-out). 2025 never
loaded. Run from repo root: python3 -I research/autonomous/work/review-C-20261230T0008Z-Q-053/review.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T0808Z-Q-049-S1/late_departure.py'
code = src.read_text().split('\ndef season(s):')[0]; assert "(HERE / 'late_departure.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, status = g['games'], g['ridge'], g['status']
rel = {int(k): v['rel'] for k, v in json.load(open(ROOT / 'research/autonomous/work/C-20261230T0008Z-Q-053/regression.json'))['reliability_by_season'].items()}
S = list(range(2016, 2025)) + [2026]; D = {}
for s in S:
    G = games(s); A = [x for x in G if x['week'] <= 9]; B = [x for x in G if 10 <= x['week'] <= 14]
    r, h = ridge(A, {}, 0.01); st = status(s)
    D[s] = [(x['hfa'], r[x['home']] - r[x['away']], x['margin'], st.get(x['home']), st.get(x['away'])) for x in B if x['home'] in r and x['away'] in r]
def ols(rows):
    X = np.array([[1, a, d] for a, d, *_ in rows], float); y = np.array([m for _, _, m, *_ in rows], float)
    return np.linalg.lstsq(X, y, rcond=None)[0]
res = {'slope_vs_reliability': {}}; elig_in, elig_loo = [], []
for s in S:
    b = ols(D[s]); bl = ols([q for t in S if t != s and t != 2026 for q in D[t]]) if s != 2026 else ols([q for t in S if t != 2026 for q in D[t]])
    res['slope_vs_reliability'][s] = {'ols_slope': round(float(b[2]), 3), 'split_half_rel': rel[s]}
    for a, d, m, sh, sa in D[s]:
        for grp, sg in ((sh, 1), (sa, -1)):
            if grp != 'eligible' or s == 2026: continue
            elig_in.append(sg * (m - (b[0] + b[1] * a + b[2] * d))); elig_loo.append(sg * (m - (bl[0] + bl[1] * a + bl[2] * d)))
def ci(v):
    v = np.array(v); rng = np.random.default_rng(20261230); B = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    return {'mean': round(float(v.mean()), 3), 'ci95': [round(float(np.percentile(B, 2.5)), 3), round(float(np.percentile(B, 97.5)), 3)], 'n': len(v)}
res['eligible_pooled_2016_2024_within_season_calibration'] = ci(elig_in); res['eligible_pooled_2016_2024_leave_one_season_out'] = ci(elig_loo)
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
