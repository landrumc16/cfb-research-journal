"""C-20261231T2012Z-Q-060: composition vs strength decomposition of the 2023-to-2026 change in between-conference
variance of mean ratings, both orders, rating penalties 0.01, 1.0 and 3.0. Preregistered in preregistration.md.
Imports games(), ridge() and conf() from C-20261230T1212Z-Q-056/schedule.py (not its output). No team names written.
2025 never loaded. Run from repo root: python3 -I research/autonomous/work/C-20261231T2012Z-Q-060/composition.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261230T1212Z-Q-056/schedule.py'
code = src.read_text().split('\ndef stats(G, cf=None):')[0]; assert "(HERE / 'schedule.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, conf = g['games'], g['ridge'], g['conf']
G = {s: games(s) for s in (2023, 2026)}; K = {s: conf(s) for s in (2023, 2026)}
def V(R, Kc, teams):
    by = defaultdict(list)
    for t in teams: by[Kc[t]].append(R[t])
    by = {c: v for c, v in by.items() if len(v) >= 6}
    m = np.array([np.mean(v) for v in by.values()]); w = np.array([len(v) for v in by.values()], float); mu = (m * w).sum() / w.sum()
    return float((w * (m - mu) ** 2).sum() / w.sum()), len(by)
out = {'by_penalty': {}}; shares = []
for lam in (0.01, 1.0, 3.0):
    R23, _ = ridge(G[2023], {}, lam); R26, _ = ridge(G[2026], {}, lam)
    T = sorted(t for t in R23 if t in R26 and K[2023].get(t) not in (None, 'FBS Independents') and K[2026].get(t) not in (None, 'FBS Independents'))
    v = {'R23K23': V(R23, K[2023], T), 'R26K26': V(R26, K[2026], T), 'R26K23': V(R26, K[2023], T), 'R23K26': V(R23, K[2026], T)}
    tot = v['R26K26'][0] - v['R23K23'][0]
    A = (v['R26K26'][0] - v['R26K23'][0]) / tot if tot > 0 else None; B = (v['R23K26'][0] - v['R23K23'][0]) / tot if tot > 0 else None
    shares.append((A, B))
    out['by_penalty'][str(lam)] = {'common_teams': len(T), 'moved': sum(K[2023][t] != K[2026][t] for t in T),
                                   'V': {k: {'var': round(x[0], 3), 'conferences': x[1]} for k, x in v.items()}, 'total_change': round(tot, 3),
                                   'composition_share_order_A': None if A is None else round(A, 3), 'composition_share_order_B': None if B is None else round(B, 3)}
if any(a is None for a, b in shares): verdict = 'inconclusive'
elif all(a > 0.5 and b > 0.5 for a, b in shares): verdict = 'supported'
elif all(a < 0.5 and b < 0.5 for a, b in shares): verdict = 'contradicted'
else: verdict = 'inconclusive'
out['preregistered_verdict'] = verdict
(HERE / 'composition.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
