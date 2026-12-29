"""Independent review of C-20261228T1608Z-Q-046 (desk B, 2026-12-29). Imports games() and ridge() from
C-20261223T1608Z-Q-025-S1/replay.py (the finding's source; not its output). Contrary check: instead of correlating two
noisy half-season ratings, fit ratings on weeks 1-7 and predict each weeks 8-14 FBS-vs-FBS game margin; report the
correlation of predicted and actual margins and the MAE per season, at penalties 0.01, 1 and 3, and 2026's rank.
Regular season; 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261228T1608Z-Q-046/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; res = {}
for lam in (0.01, 1.0, 3.0):
    by = {}
    for s in S:
        G = games(s); A = [x for x in G if x['week'] <= 7]; B = [x for x in G if 8 <= x['week'] <= 14]
        r, h = ridge(A, {}, lam); T = [x for x in B if x['home'] in r and x['away'] in r]
        p = np.array([h * x['hfa'] + r[x['home']] - r[x['away']] for x in T]); y = np.array([x['margin'] for x in T], float)
        by[s] = {'games': len(T), 'corr_pred_actual': round(float(np.corrcoef(p, y)[0, 1]), 4), 'mae': round(float(np.abs(y - p).mean()), 2)}
    rank = 1 + sum(by[s]['corr_pred_actual'] < by[2026]['corr_pred_actual'] for s in S[:-1])
    ref = [by[s]['corr_pred_actual'] for s in S[:-1]]
    res[str(lam)] = {'by_season': by, 'corr_2026': by[2026]['corr_pred_actual'], 'corr_range_2016_2024': [min(ref), max(ref)], 'rank_2026_lowest_is_1': rank}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: {kk: v[kk] for kk in ('corr_2026', 'corr_range_2016_2024', 'rank_2026_lowest_is_1')} for k, v in res.items()}, indent=1))
