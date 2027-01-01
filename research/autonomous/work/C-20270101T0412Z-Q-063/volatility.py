"""C-20270101T0412Z-Q-063: week-to-week volatility of weekly-updated FBS ridge ratings, weeks 5-14, 2016-2024 and 2026.
Preregistered in preregistration.md. Imports games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py (not its
output). No team names written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20270101T0412Z-Q-063/volatility.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]
def season(s):
    G = games(s); R = {w: ridge([x for x in G if x['week'] < w], {}, 1.0)[0] for w in range(5, 16)}
    trans = {}
    for w in range(5, 15):
        played = {x['home'] for x in G if x['week'] == w} | {x['away'] for x in G if x['week'] == w}
        trans[w] = [abs(R[w + 1][t] - R[w][t]) for t in played if t in R[w] and t in R[w + 1]]
    return trans, float(np.std(list(R[15].values()), ddof=1))
by, T = {}, {}
for s in S:
    tr, sd = season(s); T[s] = tr; allv = [v for w in tr for v in tr[w]]
    by[s] = {'team_weeks': len(allv), 'V': round(float(np.mean(allv)), 3), 'sd_end_ratings': round(sd, 3), 'V_rel': round(float(np.mean(allv)) / sd, 4),
             'V_5_9': round(float(np.mean([v for w in range(5, 10) for v in tr[w]])), 3), 'V_10_14': round(float(np.mean([v for w in range(10, 15) for v in tr[w]])), 3)}
ws = list(range(5, 15)); rng = np.random.default_rng(20270101)
B = [np.mean([v for k in rng.integers(0, len(ws), len(ws)) for v in T[2026][ws[k]]]) for _ in range(2000)]
ci = [round(float(np.percentile(B, 2.5)), 3), round(float(np.percentile(B, 97.5)), 3)]
ref = [by[s]['V'] for s in S[:-1]]; v = by[2026]['V']
out = {'by_season': by, 'V_2026': v, 'ci95_2026': ci, 'range_2016_2024': [min(ref), max(ref)],
       'preregistered_verdict': 'supported' if ci[0] > max(ref) else 'contradicted' if v <= max(ref) else 'inconclusive'}
(HERE / 'volatility.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
