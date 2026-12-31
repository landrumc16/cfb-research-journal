"""C-20261231T1212Z-Q-057-S1: between-conference spread of FBS strength per regular season 2016-2024 and 2026, at
rating penalties 0.01, 1.0 and 3.0, with a split-half noise correction. Preregistered in preregistration.md. Imports
games(), ridge() and conf() from C-20261230T1212Z-Q-056/schedule.py (not its output). No team names written. 2025 never
loaded. Run from repo root: python3 -I research/autonomous/work/C-20261231T1212Z-Q-057-S1/conf_spread.py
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
S = list(range(2016, 2025)) + [2026]
def cmeans(G, cf, lam):
    r, _ = ridge(G, {}, lam); by = defaultdict(list)
    for t, v in r.items():
        c = cf.get(t)
        if c and c != 'FBS Independents': by[c].append(v)
    return {c: (float(np.mean(v)), len(v)) for c, v in by.items() if len(v) >= 8}
def spread(M):
    m = np.array([v[0] for v in M.values()]); w = np.array([v[1] for v in M.values()], float); mu = (m * w).sum() / w.sum()
    return float(np.sqrt((w * (m - mu) ** 2).sum() / w.sum()))
out = {'by_penalty': {}}; flags = []
data = {s: (games(s), conf(s)) for s in S}
xconf = {s: sum(1 for x in data[s][0] if data[s][1].get(x['home']) != data[s][1].get(x['away'])) for s in S}
for lam in (0.01, 1.0, 3.0):
    by = {}
    for s in S:
        G, cf = data[s]; M = cmeans(G, cf, lam); B = spread(M); rng = np.random.default_rng(20261231 + s); rs = []
        for _ in range(20):
            idx = rng.permutation(len(G)); a = cmeans([G[i] for i in idx[: len(G) // 2]], cf, lam); b = cmeans([G[i] for i in idx[len(G) // 2:]], cf, lam)
            k = sorted(set(a) & set(b) & set(M))
            if len(k) >= 3: rs.append(np.corrcoef([a[c][0] for c in k], [b[c][0] for c in k])[0, 1])
        rh = float(np.mean(rs)); rel = 2 * rh / (1 + rh)
        by[s] = {'conferences': len(M), 'B': round(B, 3), 'r_half': round(rh, 3), 'rel': round(rel, 3), 'B_corrected': round(B * np.sqrt(rel), 3) if rel > 0 else None}
    ref = [by[s]['B_corrected'] for s in S[:-1] if by[s]['B_corrected'] is not None]; v = by[2026]['B_corrected']
    st = 'above' if v is not None and v > max(ref) else 'within' if v is not None and min(ref) <= v <= max(ref) else 'other'
    flags.append(st); out['by_penalty'][str(lam)] = {'by_season': by, 'B_corrected_2026': v, 'range_2016_2024': [min(ref), max(ref)], 'status_2026': st}
out['cross_conference_games'] = xconf
out['preregistered_verdict'] = 'supported' if all(f == 'above' for f in flags) else 'contradicted' if all(f == 'within' for f in flags) else 'inconclusive'
(HERE / 'conf_spread.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != 'by_season'} if k == 'by_penalty' else v) for k, v in out.items()}, indent=1, default=str))
for lam, v in out['by_penalty'].items(): print(lam, {s: (x['B'], x['rel'], x['B_corrected']) for s, x in v['by_season'].items()})
