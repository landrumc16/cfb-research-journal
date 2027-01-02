"""C-20270102T0407Z-Q-069: effect of capping fitted margins (28, 21) in the no-prior replay ridge on weeks 5-8 Brier,
FBS-vs-FBS regular seasons 2016-2024 and 2026. Preregistered in preregistration.md. 2025 never loaded. No team names.
Run from the repository root: python3 -I research/autonomous/work/C-20270102T0407Z-Q-069/caps.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
S = list(range(2016, 2025)) + [2026]; CAPS = [None, 28, 21]
def run(s):
    assert s != 2025
    G = games(s); rows = []  # one row per forecast game: outcome, then (p, fav_correct) per cap
    for w in range(5, 9):
        past = [x for x in G if x['week'] < w]; fits = []
        for c in CAPS:
            pc = [x | {'margin': x['margin'] if c is None else max(-c, min(c, x['margin']))} for x in past]
            fits.append(ridge(pc, {}, 3.0, h_fixed=2.5 if not pc else None))
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            y = int(x['margin'] > 0); row = [y]
            for r, h in fits:
                m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0); row.append(((Phi(m / 16) - y) ** 2, int((m > 0) == bool(y))))
            rows.append(row)
    return rows
R = {s: run(s) for s in S}
def summ(rows):
    b = [float(np.mean([r[k + 1][0] for r in rows])) for k in range(len(CAPS))]; f = [float(np.mean([r[k + 1][1] for r in rows])) for k in range(len(CAPS))]
    return b, f
by = {}
for s in S:
    b, f = summ(R[s])
    by[s] = {'games': len(R[s]), 'brier_uncapped': round(b[0], 4), 'brier_cap28': round(b[1], 4), 'brier_cap21': round(b[2], 4),
             'D_28': round(b[0] - b[1], 4), 'D_21': round(b[0] - b[2], 4),
             'fav_uncapped': round(f[0], 4), 'fav_cap28': round(f[1], 4), 'fav_cap21': round(f[2], 4)}
E26 = np.array([[r[1][0] - r[3][0], r[1][0] - r[2][0]] for r in R[2026]]); rng = np.random.default_rng(20270102)
B = [E26[rng.integers(0, len(E26), len(E26))].mean(0) for _ in range(2000)]; B = np.array(B)
ci21 = [round(float(np.percentile(B[:, 0], q)), 4) for q in (2.5, 97.5)]; ci28 = [round(float(np.percentile(B[:, 1], q)), 4) for q in (2.5, 97.5)]
ref = [by[s]['D_21'] for s in S[:-1]]; v = by[2026]['D_21']
out = {'by_season': by, 'D_21_2026': v, 'D_21_ci95_2026': ci21, 'D_28_ci95_2026': ci28,
       'D_21_range_2016_2024': [min(ref), max(ref)], 'D_21_median_2016_2024': round(float(np.median(ref)), 4),
       'rank_2026_D_21_of_10_high_to_low': sorted(S, key=lambda s: -by[s]['D_21']).index(2026) + 1,
       'rank_2026_D_28_of_10_high_to_low': sorted(S, key=lambda s: -by[s]['D_28']).index(2026) + 1,
       'preregistered_verdict': 'supported' if (v > max(ref) and ci21[0] > 0) else 'contradicted' if v <= float(np.median(ref)) else 'inconclusive'}
(HERE / 'caps.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, by[s])
