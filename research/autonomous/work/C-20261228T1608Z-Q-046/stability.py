"""C-20261228T1608Z-Q-046: within-season stability of FBS team strength, weeks 1-7 vs weeks 8-14, 2016-2024 and 2026.
Reuses games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py. 2025 never loaded. Preregistered.
Run from the repository root: python3 -I research/autonomous/work/C-20261228T1608Z-Q-046/stability.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert '.write_text(' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]
def pairs(s, lam):
    G = games(s); A = [x for x in G if x['week'] <= 7]; B = [x for x in G if 8 <= x['week'] <= 14]
    cnt = lambda H: defaultdict(int, {t: sum(1 for x in H if t in (x['home'], x['away'])) for t in {x['home'] for x in H} | {x['away'] for x in H}})
    ca, cb = cnt(A), cnt(B); keep = sorted(t for t in set(ca) & set(cb) if ca[t] >= 3 and cb[t] >= 3)
    if lam is None:
        def raw(H):
            d = defaultdict(list)
            for x in H: d[x['home']].append(x['margin']); d[x['away']].append(-x['margin'])
            return {t: float(np.mean(v)) for t, v in d.items()}
        ra, rb = raw(A), raw(B)
    else:
        ra, rb = ridge(A, {}, lam)[0], ridge(B, {}, lam)[0]
    return np.array([[ra[t], rb[t]] for t in keep])
r = lambda P: float(np.corrcoef(P[:, 0], P[:, 1])[0, 1])
out = {'by_season': {}}
for s in S:
    P1, P0, Pr = pairs(s, 1.0), pairs(s, 0.01), pairs(s, None)
    out['by_season'][s] = {'teams': len(P1), 'r_ridge_pen1': round(r(P1), 4), 'r_ridge_pen001': round(r(P0), 4), 'r_raw_margin': round(r(Pr), 4)}
P = pairs(2026, 1.0); rng = np.random.default_rng(20261228)
B = [r(P[rng.integers(0, len(P), len(P))]) for _ in range(2000)]
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
ref = [out['by_season'][s]['r_ridge_pen1'] for s in S[:-1]]; lo, hi = min(ref), max(ref); v = out['by_season'][2026]['r_ridge_pen1']
out |= {'ci95_r_2026': ci, 'range_r_2016_2024': [lo, hi], 'preregistered_verdict': 'supported' if ci[1] < lo else 'contradicted' if lo <= v <= hi else 'inconclusive'}
(HERE / 'stability.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
