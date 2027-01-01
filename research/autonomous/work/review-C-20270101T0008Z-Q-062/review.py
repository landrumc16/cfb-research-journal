"""Independent review of C-20270101T0008Z-Q-062 (desk B, 2027-01-01). Imports the finding's groups() and spread() (not
its output step). Contrary checks: (1) leave-one-conference-out range of the spread for each season (sensitivity to
conference set, which changes from 10 to 9 to 10); (2) the talent-vs-rating correlation without 2020. 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/review-C-20270101T0008Z-Q-062/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20270101T0008Z-Q-062/talent_spread.py'
code = src.read_text().split("\nout = {'by_season': {}}; GR = {}")[0]; assert "(HERE / 'talent_spread.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
groups, spread, S = g['groups'], g['spread'], g['S']
res = {'loco': {}}
for s in S:
    by, _ = groups(s); vals = [spread({k: v for k, v in by.items() if k != c}) for c in by]
    res['loco'][s] = {'full': round(spread(by), 3), 'min': round(min(vals), 3), 'max': round(max(vals), 3)}
ref = [res['loco'][s]['max'] for s in range(2019, 2024)]
res['2026_loco_min_vs_2019_2023_full_max'] = {'2026_min': res['loco'][2026]['min'], '2019_2023_full_max': max(res['loco'][s]['full'] for s in range(2019, 2024))}
d = json.load(open(ROOT / 'research/autonomous/work/C-20270101T0008Z-Q-062/talent_spread.json'))
S2 = [s for s in S if s != 2020]; ts = [d['by_season'][str(s)]['sd_conf_mean_blue4'] for s in S2]; rs = [d['rating_spread_pen1_corrected'][str(s)] for s in S2]
res['corr_without_2020'] = round(float(np.corrcoef(ts, rs)[0, 1]), 3)
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
