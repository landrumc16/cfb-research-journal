"""C-20261230T2012Z-Q-056-S1: decomposition of FBS schedule-strength variance into conference and non-conference parts,
2023, 2024 and 2026 regular seasons, at rating penalties 0.01, 1.0 and 3.0. Preregistered in preregistration.md.
Imports games(), ridge() and conf() from C-20261230T1212Z-Q-056/schedule.py (not its output). No team names written.
2025 never loaded. Run from repo root: python3 -I research/autonomous/work/C-20261230T2012Z-Q-056-S1/decompose.py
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
def parts(s, lam):
    G = games(s); cf = conf(s); r, _ = ridge(G, {}, lam); opp = defaultdict(lambda: {'c': [], 'n': []})
    for x in G:
        same = cf.get(x['home']) == cf.get(x['away']) and cf.get(x['home']) != 'FBS Independents'
        opp[x['home']]['c' if same else 'n'].append(r[x['away']]); opp[x['away']]['c' if same else 'n'].append(r[x['home']])
    A, B = [], []
    for t, v in opp.items():
        n = len(v['c']) + len(v['n'])
        if n < 6: continue
        A.append(sum(v['c']) / n); B.append(sum(v['n']) / n)
    A, B = np.array(A), np.array(B); c = np.cov(A, B, ddof=1)
    return {'var_a': float(c[0, 0]), 'var_b': float(c[1, 1]), 'cov_ab': float(c[0, 1]), 'var_ss': float(np.var(A + B, ddof=1)), 'teams': len(A)}
out = {'by_penalty': {}}; verdict_parts = []
for lam in (0.01, 1.0, 3.0):
    P = {s: parts(s, lam) for s in (2023, 2024, 2026)}
    def dec(s1, s0):
        dV = P[s1]['var_ss'] - P[s0]['var_ss']; conf_part = (P[s1]['var_a'] - P[s0]['var_a']) + (P[s1]['cov_ab'] - P[s0]['cov_ab'])
        return {'dV': round(dV, 3), 'conference_share': round(conf_part / dV, 3) if dV > 0 else None}
    out['by_penalty'][str(lam)] = {'components': {s: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in P[s].items()} for s in P},
                                   'dec_2026_vs_2023': dec(2026, 2023), 'dec_2024_vs_2023': dec(2024, 2023)}
    verdict_parts.append(out['by_penalty'][str(lam)]['dec_2026_vs_2023'])
if all(v['dV'] > 0 for v in verdict_parts) and all(v['conference_share'] > 0.5 for v in verdict_parts): verdict = 'supported'
elif all(v['dV'] > 0 for v in verdict_parts) and all(v['conference_share'] < 0.5 for v in verdict_parts): verdict = 'contradicted'
else: verdict = 'inconclusive'
out['preregistered_verdict'] = verdict
(HERE / 'decompose.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
