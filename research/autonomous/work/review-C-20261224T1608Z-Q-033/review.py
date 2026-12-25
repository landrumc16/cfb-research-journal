"""Independent review of C-20261224T1608Z-Q-033 (desk B, 2026-12-25). Imports the finding's code (not its output
step). Contrary checks: (1) margin-weighted special-teams difference, using the margin coefficients estimated in the
desk B review of C-20261224T0008Z-Q-023-S1 (pooled 2016-2024: FG POE 1.564, net return TD 1.354 per point), since one
accounting point need not equal one point of margin; (2) the two components separately; (3) leave-one-season-out A.
Regular season 2017-2024; 2025 never opened. Run from repo root:
python3 -I research/autonomous/work/review-C-20261224T1608Z-Q-033/review.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]; assert "(HERE / 'st_gap.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, select, ST = g['rows'], g['select'], g['ST']
coef = json.load(open(ROOT / 'research/autonomous/work/review-C-20261224T0008Z-Q-023-S1/review.json'))['pooled_2016_2024_season_fe_team_clustered']
WF, WR = coef['fg_poe_coef'], coef['ret_td_coef']
def comps(rs):
    out = []
    for i, sg, A, _ in select(rs):
        r = rs[i]; P, O = (r['home'], r['away']) if sg == 1 else (r['away'], r['home']); a, b = ST[r['s']][P], ST[r['s']][O]
        out.append({'s': r['s'], 'A': A, 'fg': a['fg_poe'] - b['fg_poe'], 'rt': a['ret_td'] - b['ret_td'],
                    'Aw': WF * (a['fg_poe'] - b['fg_poe']) + WR * (a['ret_td'] - b['ret_td'])})
    return out
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
seasons = sorted(by)
def stat(rs):
    c = comps(rs); return {k: float(np.mean([x[k] for x in c])) for k in ('A', 'fg', 'rt', 'Aw')} | {'n': len(c)}
pt = stat(rows); rng = np.random.default_rng(20261225); B = defaultdict(list)
for _ in range(2000):
    s = stat([r for k in rng.integers(0, len(seasons), len(seasons)) for r in by[seasons[k]]])
    for k in ('A', 'fg', 'rt', 'Aw'): B[k].append(s[k])
res = {'weights_from_review_Q023S1': {'fg_poe': WF, 'ret_td': WR}, 'n_games': pt['n'],
       **{k: {'mean': round(pt[k], 3), 'ci95_season_block': [round(float(np.percentile(B[k], q)), 3) for q in (2.5, 97.5)]} for k in ('A', 'fg', 'rt', 'Aw')},
       'leave_one_season_out_A': {s: round(stat([r for r in rows if r['s'] != s])['A'], 3) for s in seasons}}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
