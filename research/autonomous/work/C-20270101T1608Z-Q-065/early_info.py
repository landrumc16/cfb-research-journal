"""C-20270101T1608Z-Q-065: how well weeks 1-4 results track ratings fitted on weeks 10-14 only, FBS-vs-FBS regular
seasons 2016-2024 and 2026. Preregistered in preregistration.md. Imports games() and ridge() from
C-20261223T1608Z-Q-025-S1/replay.py (not its output). No team names written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20270101T1608Z-Q-065/early_info.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]
def season(s, lam):
    assert s != 2025
    G = games(s); E = [x for x in G if 1 <= x['week'] <= 4]; L = [x for x in G if 10 <= x['week'] <= 14]
    def cnt(gs):
        c = defaultdict(int)
        for x in gs: c[x['home']] += 1; c[x['away']] += 1
        return c
    ce, cl = cnt(E), cnt(L); keep = sorted(t for t in ce if ce[t] >= 2 and cl.get(t, 0) >= 2)
    re_, _ = ridge(E, {}, lam); rl, _ = ridge(L, {}, lam)
    mm = defaultdict(list)
    for x in E: mm[x['home']].append(x['margin']); mm[x['away']].append(-x['margin'])
    a = np.array([np.mean(mm[t]) for t in keep]); b = np.array([re_[t] for t in keep]); y = np.array([rl[t] for t in keep])
    return {'teams': len(keep), 'early_games': len(E), 'late_games': len(L),
            'r_adjusted': float(np.corrcoef(b, y)[0, 1]), 'r_unadjusted': float(np.corrcoef(a, y)[0, 1])}, (b, y)
out = {}
for lam in (1.0, 3.0):
    by = {}
    for s in S:
        res, xy = season(s, lam); by[s] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}
        if s == 2026 and lam == 1.0: b26, y26 = xy
    out[f'penalty_{lam}'] = by
by = out['penalty_1.0']; rng = np.random.default_rng(20270101); n = len(b26); B = []
for _ in range(2000):
    i = rng.integers(0, n, n); B.append(float(np.corrcoef(b26[i], y26[i])[0, 1]))
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
ref = [by[s]['r_adjusted'] for s in S[:-1]]; v = by[2026]['r_adjusted']
out |= {'r_adjusted_2026': v, 'ci95_2026': ci, 'range_2016_2024': [min(ref), max(ref)],
        'rank_2026_of_10_low_to_high': 1 + sum(x < v for x in ref),
        'preregistered_verdict': 'supported' if ci[1] < min(ref) else 'contradicted' if v >= min(ref) else 'inconclusive'}
(HERE / 'early_info.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if not k.startswith('penalty')}, indent=1))
for lam in ('penalty_1.0', 'penalty_3.0'):
    for s in S: print(lam, s, out[lam][s])
