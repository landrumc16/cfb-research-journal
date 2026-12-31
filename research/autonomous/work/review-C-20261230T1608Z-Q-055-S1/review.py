"""Independent review of C-20261230T1608Z-Q-055-S1 (desk B, 2026-12-31). Imports the finding's code (not its output
step). Contrary check of evidence_against item 2 (H0 uncertainty): recompute the test-season dMAE of a fixed home edge
(lambda 0) for H0 values from (a) each leave-one-season-out mean of the 2016-2020 full-season edges, (b) full-season
edges at ridge penalties 0.01 and 1.0 instead of 3.0, and (c) a grid 2.0 to 4.0. 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261230T1608Z-Q-055-S1/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261230T1608Z-Q-055-S1/home_shrink.py'
code = src.read_text().split("\nLAMS = (0.0")[0]; assert "(HERE / 'home_shrink.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
P, TRS, TES, games, ridge = g['P'], g['TRS'], g['TES'], g['games'], g['ridge']
TE = [q for s in TES for q in P[s]]
mae = lambda Q, H: float(np.mean([abs(q['margin'] - (H * q['hfa'] + q['d'])) for q in Q]))
orig = float(np.mean([abs(q['margin'] - (q['h'] * q['hfa'] + q['d'])) for q in TE]))
full = {lam: {s: float(ridge(games(s), {}, lam)[1]) for s in TRS} for lam in (0.01, 1.0, 3.0)}
res = {'MAE_test_original': round(orig, 4)}
res['loso_H0_pen3'] = {s: {'H0': round(float(np.mean([v for t, v in full[3.0].items() if t != s])), 3)} for s in TRS}
for s in TRS: res['loso_H0_pen3'][s]['dMAE'] = round(mae(TE, res['loso_H0_pen3'][s]['H0']) - orig, 4)
res['H0_by_penalty'] = {str(l): {'H0': round(float(np.mean(list(v.values()))), 3), 'dMAE': round(mae(TE, float(np.mean(list(v.values())))) - orig, 4)} for l, v in full.items()}
res['grid'] = {str(H): round(mae(TE, H) - orig, 4) for H in (2.0, 2.5, 3.0, 3.5, 4.0)}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
