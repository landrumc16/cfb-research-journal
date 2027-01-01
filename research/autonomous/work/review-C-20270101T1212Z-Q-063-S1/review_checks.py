"""Desk A review checks for C-20270101T1212Z-Q-063-S1: penalty sensitivity (0.01, 3.0) of the noise ratio N and the
rule with 2020 (short season) excluded from the reference range. Imports games() and ridge() as noise.py does.
2025 never loaded. Run from repo root: python3 -I research/autonomous/work/review-C-20270101T1212Z-Q-063-S1/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; out = {}
for lam in (0.01, 3.0):
    by = {}
    for s in S:
        assert s != 2025
        G = games(s); r, _ = ridge(G, {}, lam); E = []
        for k, x in enumerate(G):
            rr, h = ridge(G[:k] + G[k + 1:], {}, lam)
            if x['home'] in rr and x['away'] in rr: E.append(x['margin'] - (h * x['hfa'] + rr[x['home']] - rr[x['away']]))
        sr = float(np.std(list(r.values()), ddof=1)); se = float(np.std(E, ddof=1))
        by[s] = {'sd_resid': round(se, 3), 'sd_rating': round(sr, 3), 'N': round(se / sr, 4)}
    ref = [by[s]['N'] for s in S[:-1]]
    out[f'penalty_{lam}'] = {'by_season': by, 'N_2026': by[2026]['N'], 'range_2016_2024': [min(ref), max(ref)],
                             'rank_2026_of_10_low_to_high': 1 + sum(v < by[2026]['N'] for v in ref)}
orig = json.loads((ROOT / 'research/autonomous/work/C-20270101T1212Z-Q-063-S1/noise.json').read_text())
ref = [orig['by_season'][str(s)]['N'] for s in S[:-1] if s != 2020]
out['penalty_1.0_excluding_2020'] = {'max_ref': max(ref), 'N_2026': orig['N_2026'], 'ci95_2026': orig['ci95_2026'],
    'verdict': 'supported' if orig['ci95_2026'][0] > max(ref) else 'contradicted' if orig['N_2026'] <= max(ref) else 'inconclusive'}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
