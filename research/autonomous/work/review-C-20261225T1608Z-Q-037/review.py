"""Independent review of C-20261225T1608Z-Q-037 (desk B, 2026-12-26). Imports the finding's code (not its output step).
Contrary checks: (1) the early period without the shortened 2020 season; (2) opponent mix by period (Group of Five vs
independents and other non-power); (3) a pooled regression of the power-side residual on a post-2021 indicator with
Group of Five opponent as a covariate. Regular season; 2025 never opened. Run from repo root:
python3 -I research/autonomous/work/review-C-20261225T1608Z-Q-037/review.py
"""
import json
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261225T1608Z-Q-037/periods.py'
code = src.read_text().split('\nprim = summary()')[0]; assert "(HERE / 'periods.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, e, side, G5, boot = g['rows'], g['e'], g['side'], g['G5'], g['boot_within']
a = side(rows, e, [2017, 2018, 2019]); b = side(rows, e, range(2022, 2025))
res = {'without_2020': {'n_2017_2019': len(a), 'M_2017_2019': round(float(a.mean()), 2), 'M_2022_2024': round(float(b.mean()), 2),
                        'D': round(float(b.mean() - a.mean()), 2), 'ci95_D': boot(a, b)}}
sel = []
for i, r in enumerate(rows):
    if not (4 <= r['w'] <= 14) or r['hc'] == r['ac'] or r['hp'] == r['ap'] or r['s'] == 2021: continue
    sg = 1 if r['hp'] else -1; oc = r['ac'] if sg == 1 else r['hc']
    sel.append({'post': int(r['s'] >= 2022), 'g5': int(oc in G5), 'oc': oc, 'res': sg * e[i]})
res['opponent_mix'] = {p: dict(Counter('Group of Five' if x['g5'] else x['oc'] for x in sel if x['post'] == p)) for p in (0, 1)}
X = np.array([[1, x['post'], x['g5']] for x in sel], float); y = np.array([x['res'] for x in sel])
bb = np.linalg.lstsq(X, y, rcond=None)[0]; rng = np.random.default_rng(20261226); B = []
for _ in range(2000):
    k = rng.integers(0, len(y), len(y)); B.append(np.linalg.lstsq(X[k], y[k], rcond=None)[0][1])
res['regression_post_with_g5_covariate'] = {'n': len(y), 'post_coef': round(float(bb[1]), 2), 'ci95': [round(float(np.percentile(B, 2.5)), 2), round(float(np.percentile(B, 97.5)), 2)], 'g5_coef': round(float(bb[2]), 2)}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
