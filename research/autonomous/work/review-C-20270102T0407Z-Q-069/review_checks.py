"""Desk A review checks for C-20270102T0407Z-Q-069: (1) rank of 2026 capped-21 Brier among ten seasons; (2) calibration:
refit the probability scale (sigma in Phi(m/sigma)) per cap on pooled 2016-2019 and 2021-2024 weeks 5-8 forecasts
(grid 10-30 by 0.25), then recompute D_21 and D_28 per season. Replay as in caps.py. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/review-C-20270102T0407Z-Q-069/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
S = list(range(2016, 2025)) + [2026]; CAPS = [None, 28, 21]; REF = [s for s in S if s not in (2020, 2026)]
M = {}
for s in S:
    assert s != 2025
    G = games(s); rows = []
    for w in range(5, 9):
        past = [x for x in G if x['week'] < w]
        fits = [ridge([x | {'margin': x['margin'] if c is None else max(-c, min(c, x['margin']))} for x in past], {}, 3.0, h_fixed=2.5 if not past else None) for c in CAPS]
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            rows.append([int(x['margin'] > 0)] + [h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0) for r, h in fits])
    M[s] = np.array(rows)
P = np.vectorize(Phi)
def brier(s, k, sig): return float(np.mean((P(M[s][:, k + 1] / sig) - M[s][:, 0]) ** 2))
grid = np.arange(10, 30.01, 0.25); sig = {}
for k, c in enumerate(CAPS):
    pool = np.vstack([M[s] for s in REF])
    sig[str(c)] = float(grid[np.argmin([np.mean((P(pool[:, k + 1] / q) - pool[:, 0]) ** 2) for q in grid])])
by = {}
for s in S:
    b16 = [brier(s, k, 16) for k in range(3)]; bf = [brier(s, k, sig[str(c)]) for k, c in enumerate(CAPS)]
    by[s] = {'brier_cap21_sigma16': round(b16[2], 4), 'D_21_fitted_sigma': round(bf[0] - bf[2], 4), 'D_28_fitted_sigma': round(bf[0] - bf[1], 4),
             'brier_uncapped_fitted': round(bf[0], 4), 'brier_cap21_fitted': round(bf[2], 4)}
ref = [by[s]['D_21_fitted_sigma'] for s in S[:-1]]
out = {'fitted_sigma_by_cap': sig, 'by_season': by,
       'rank_2026_worst_cap21_sigma16_of_10': sorted(S, key=lambda s: -by[s]['brier_cap21_sigma16']).index(2026) + 1,
       'D_21_fitted_2026': by[2026]['D_21_fitted_sigma'], 'D_21_fitted_range_2016_2024': [min(ref), max(ref)],
       'D_21_fitted_median_2016_2024': round(float(np.median(ref)), 4),
       'rank_2026_D_21_fitted_of_10_high_to_low': sorted(S, key=lambda s: -by[s]['D_21_fitted_sigma']).index(2026) + 1}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, by[s])
