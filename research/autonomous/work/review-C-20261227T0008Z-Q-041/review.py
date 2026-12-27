"""Independent review of C-20261227T0008Z-Q-041 (desk B, 2026-12-27). Imports the finding's load() (not its output
step). Contrary checks: (1) drive_plays per drive on ALL rows (the 'defect' rows are mostly garbage-time games per the
desk B ESCALATIONS note of 2026-12-21, so dropping them selects closer games); (2) all seasons restricted to weeks 1-14
like 2026; (3) excluded-row share by season and by final margin. Regular season FBS-vs-FBS; 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/review-C-20261227T0008Z-Q-041/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261227T0008Z-Q-041/drives.py'
code = src.read_text().split('\nD = {s: load(s)')[0]; assert "(HERE / 'drives.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
load, clean, S = g['load'], g['clean'], g['S']
D = {s: load(s) for s in S}
f = lambda X, k: sum(r['off'][k] for r in X)
res = {'by_season': {}}
for s in S:
    R = D[s]; R14 = [r for r in R if r['week'] <= 14]; C = [r for r in R if clean(r)]
    big = [r for r in R if abs(r['pf'] - r['pa']) >= 28]; close = [r for r in R if abs(r['pf'] - r['pa']) <= 8]
    res['by_season'][s] = {'B_all_rows': round(f(R, 'drive_plays') / f(R, 'drives'), 3), 'A_weeks_1_14': round(f(R14, 'plays') / f(R14, 'drives'), 3),
                           'B_clean_weeks_1_14': round(f([r for r in R14 if clean(r)], 'drive_plays') / f([r for r in R14 if clean(r)], 'drives'), 3),
                           'B_all_weeks_1_14': round(f(R14, 'drive_plays') / f(R14, 'drives'), 3),
                           'excluded_share': round(1 - len(C) / len(R), 3), 'excluded_share_margin_28plus': round(float(np.mean([not clean(r) for r in big])), 3),
                           'excluded_share_margin_0_8': round(float(np.mean([not clean(r) for r in close])), 3), 'share_margin_28plus': round(len(big) / len(R), 3)}
ref = [s for s in S if s != 2026]
for k in ('B_all_rows', 'A_weeks_1_14', 'B_clean_weeks_1_14', 'B_all_weeks_1_14'):
    vals = [res['by_season'][s][k] for s in ref]
    res[k] = {'2026': res['by_season'][2026][k], 'max_2016_2024': max(vals), 'above_max': res['by_season'][2026][k] > max(vals)}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: v for k, v in res.items() if k != 'by_season'}, indent=1))
for s in S: print(s, res['by_season'][s])
