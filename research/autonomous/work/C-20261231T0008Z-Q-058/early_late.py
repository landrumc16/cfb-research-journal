"""C-20261231T0008Z-Q-058: fixed (previous-seasons) home edge vs weekly in-season edge in the no-prior replay, gain in
weeks 5-8 vs weeks 9-14, test seasons 2017-2024. Reuses predictability.py run() with the same patch as
C-20261230T1608Z-Q-055-S1. 2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261231T0008Z-Q-058/early_late.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\nnop = {s: run(s, False) for s in S}')[0]
old = "'am': abs(x['margin'])})"; assert old in code
code = code.replace(old, "'am': abs(x['margin']), 'h': h, 'd': m - h * x['hfa'], 'hfa': x['hfa'], 'margin': x['margin'], 's': s})", 1)
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
run, games, ridge = g['run'], g['games'], g['ridge']
full = {s: float(ridge(games(s), {}, 3.0)[1]) for s in range(2016, 2025)}
rows = []
for s in range(2017, 2025):
    H0 = float(np.mean([full[t] for t in range(2016, s)]))
    for q in run(s, False):
        gq = abs(q['margin'] - (H0 * q['hfa'] + q['d'])) - abs(q['margin'] - (q['h'] * q['hfa'] + q['d']))
        rows.append({'s': s, 'w': q['w'], 'g': gq, 'h': q['h'], 'hfa': q['hfa'], 'H0': H0})
E = [q for q in rows if q['w'] <= 8]; L = [q for q in rows if q['w'] >= 9]
def blocks(Q):
    b = defaultdict(list)
    for q in Q: b[(q['s'], q['w'])].append(q['g'])
    return list(b.values())
be, bl = blocks(E), blocks(L); rng = np.random.default_rng(20261231); B = []
for _ in range(2000):
    e = [v for k in rng.integers(0, len(be), len(be)) for v in be[k]]; l = [v for k in rng.integers(0, len(bl), len(bl)) for v in bl[k]]
    B.append(np.mean(e) - np.mean(l))
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
mg = lambda Q: round(float(np.mean([q['g'] for q in Q])), 4)
D = mg(E) - mg(L)
out = {'n_weeks_5_8': len(E), 'n_weeks_9_14': len(L), 'mean_gain_weeks_5_8': mg(E), 'mean_gain_weeks_9_14': mg(L), 'Delta': round(D, 4), 'ci95_Delta': ci,
       'preregistered_verdict': 'supported' if ci[1] < 0 else 'contradicted' if ci[0] > 0 else 'inconclusive',
       'secondary': {'H0_by_season': {s: round(next(q['H0'] for q in rows if q['s'] == s), 3) for s in range(2017, 2025)},
                     'mean_gain_by_season': {s: {'w5_8': mg([q for q in E if q['s'] == s]), 'w9_14': mg([q for q in L if q['s'] == s])} for s in range(2017, 2025)},
                     'mean_in_season_h_home_games': {'w5_8': round(float(np.mean([q['h'] for q in E if q['hfa']])), 3), 'w9_14': round(float(np.mean([q['h'] for q in L if q['hfa']])), 3)}}}
(HERE / 'early_late.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
