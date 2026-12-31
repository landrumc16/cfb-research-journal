"""C-20261231T0412Z-Q-057: realignment counterfactual for FBS schedule-strength variance (2023 structure with 2026
ratings), at rating penalties 0.01, 1.0 and 3.0. Preregistered in preregistration.md. Imports games(), ridge() and
conf() from C-20261230T1212Z-Q-056/schedule.py (not its output). No team names written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20261231T0412Z-Q-057/counterfactual.py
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
def counts(s):
    c = defaultdict(lambda: [0, 0, []])
    for x in G[s]:
        same = K[s].get(x['home']) == K[s].get(x['away']) and K[s].get(x['home']) != 'FBS Independents'
        for t, o in ((x['home'], x['away']), (x['away'], x['home'])):
            if same: c[t][0] += 1
            else: c[t][1] += 1; c[t][2].append(o)
    return c
C = {s: counts(s) for s in (2023, 2026)}
common = sorted(t for t in C[2023] if t in C[2026] and K[2023].get(t) not in (None, 'FBS Independents')
                and sum(C[2023][t][:2]) >= 6 and sum(C[2026][t][:2]) >= 6)
moved = sum(K[2023].get(t) != K[2026].get(t) for t in common)
def ss(t, R, struct, cnt):
    nc, nn, opp = cnt[t]; n = nc + nn
    mates = [u for u, k in struct.items() if k == struct.get(t) and u != t and u in R]
    cpart = (nc / n) * np.mean([R[u] for u in mates]) if nc and mates else 0.0
    npart = (nn / n) * np.mean([R[o] for o in opp if o in R]) if nn else 0.0
    return cpart + npart
out = {'common_teams': len(common), 'common_teams_conference_changed': moved, 'by_penalty': {}}; shares = []
for lam in (0.01, 1.0, 3.0):
    R23, _ = ridge(G[2023], {}, lam); R26, _ = ridge(G[2026], {}, lam)
    v = lambda R, st, cnt: float(np.var([ss(t, R, st, cnt) for t in common], ddof=1))
    V23, V26, Vcf = v(R23, K[2023], C[2023]), v(R26, K[2026], C[2026]), v(R26, K[2023], C[2026])
    share = (V26 - Vcf) / (V26 - V23) if V26 > V23 else None; shares.append(share)
    out['by_penalty'][str(lam)] = {'V23': round(V23, 3), 'V26': round(V26, 3), 'Vcf_2023_structure_2026_ratings': round(Vcf, 3), 'realignment_share': None if share is None else round(share, 3)}
out['preregistered_verdict'] = 'inconclusive' if any(s is None for s in shares) else 'supported' if all(s > 0.5 for s in shares) else 'contradicted' if all(s < 0.5 for s in shares) else 'inconclusive'
(HERE / 'counterfactual.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
