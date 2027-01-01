"""C-20270101T1212Z-Q-063-S1: game-level noise relative to strength spread (leave-one-game-out ridge residual SD over
rating SD), FBS-vs-FBS regular seasons 2016-2024 and 2026. Preregistered in preregistration.md. Imports games() and
ridge() from C-20261223T1608Z-Q-025-S1/replay.py (not its output). No team names written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20270101T1212Z-Q-063-S1/noise.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; by = {}; E26 = None
for s in S:
    G = games(s); r, _ = ridge(G, {}, 1.0); E = []
    for k, x in enumerate(G):
        rr, h = ridge(G[:k] + G[k + 1:], {}, 1.0)
        if x['home'] in rr and x['away'] in rr: E.append(x['margin'] - (h * x['hfa'] + rr[x['home']] - rr[x['away']]))
    E = np.array(E); sr = float(np.std(list(r.values()), ddof=1))
    by[s] = {'games': len(E), 'sd_resid': round(float(np.std(E, ddof=1)), 3), 'sd_rating': round(sr, 3), 'N': round(float(np.std(E, ddof=1)) / sr, 4)}
    if s == 2026: E26, sr26 = E, sr
rng = np.random.default_rng(20270101); B = [np.std(E26[rng.integers(0, len(E26), len(E26))], ddof=1) / sr26 for _ in range(2000)]
ci = [round(float(np.percentile(B, 2.5)), 4), round(float(np.percentile(B, 97.5)), 4)]
ref = [by[s]['N'] for s in S[:-1]]; v = by[2026]['N']
out = {'by_season': by, 'N_2026': v, 'ci95_2026': ci, 'range_2016_2024': [min(ref), max(ref)],
       'preregistered_verdict': 'supported' if ci[0] > max(ref) else 'contradicted' if v <= max(ref) else 'inconclusive'}
(HERE / 'noise.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
