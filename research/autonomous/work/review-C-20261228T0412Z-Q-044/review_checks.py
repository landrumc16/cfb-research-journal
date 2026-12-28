"""Independent review checks for C-20261228T0412Z-Q-044 (not part of the finding).
Uses the finding's no-prior replay (predictability.py run(), patched only to keep the predicted margin m).
Per season, weeks 5-14: (a) Brier skill against a constant forecast at that season's home-win rate (difficulty-
adjusted); (b) Brier at the best fixed sigma for that season (grid 10-24), to see whether the preset sigma of 16 is
what makes 2026 look hard; (c) the share of games with |m| < 7 (close by the replay's own forecast).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261228T0412Z-Q-044/review_checks.py
"""
import json, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\nnop = {s: run(s, False) for s in S}')[0]
old = "'am': abs(x['margin'])})"; assert old in code
code = code.replace(old, "'am': abs(x['margin']), 'm': m})", 1)
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
Phi, S, run = g['Phi'], g['S'], g['run']
out = {}
for s in S:
    P = run(s, False); y = np.array([q['y'] for q in P], float); m = np.array([q['m'] for q in P]); p = np.array([q['p'] for q in P])
    b = float(((p - y) ** 2).mean()); base = float(((y.mean() - y) ** 2).mean())
    grid = {sg: float(((np.array([Phi(v / sg) for v in m]) - y) ** 2).mean()) for sg in range(10, 25)}
    best = min(grid, key=grid.get)
    out[s] = {'games': len(P), 'brier_sigma16': round(b, 4), 'brier_const_home_rate': round(base, 4), 'skill_vs_const': round(1 - b / base, 3),
              'best_sigma': best, 'brier_best_sigma': round(grid[best], 4), 'share_abs_pred_margin_lt_7': round(float((np.abs(m) < 7).mean()), 3)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out))
