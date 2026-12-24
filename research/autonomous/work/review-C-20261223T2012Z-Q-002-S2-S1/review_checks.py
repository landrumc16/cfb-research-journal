"""Independent review checks for C-20261223T2012Z-Q-002-S2-S1 (not part of the finding).
1. Non-linear regression to the mean: each off-season change's year-1 change in ppd percentile minus the mean change
   of continuing-coach teams in the same prior-percentile decile (same season pool 2017-2024); compare top third vs rest.
2. Leave-one-target-season-out D from the finding's primary model.
3. Influence: D after dropping the three largest year-1 drops among top-third off-season changes.
Team-clustered bootstrap for check 1 (2,000 reps, seed 20261224).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261223T2012Z-Q-002-S2-S1/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T2012Z-Q-002-S2-S1/hiredaway.py'
code = src.read_text().split('\nprim = block(rows)')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
rows, fit = g['rows'], g['fit']
dec = lambda p: min(int(p // 10), 9)
def matched(rs):
    cont = defaultdict(list)
    for r in rs:
        if not r['change']: cont[dec(r['ppd_prev'])].append(r['ppd'] - r['ppd_prev'])
    exp = {k: np.mean(v) for k, v in cont.items()}
    res = {'top': [], 'rest': []}
    for r in rs:
        if r['OFF'] and dec(r['ppd_prev']) in exp:
            res['top' if r['OFF_top'] else 'rest'].append(r['ppd'] - r['ppd_prev'] - exp[dec(r['ppd_prev'])])
    return res
m = matched(rows); D = np.mean(m['top']) - np.mean(m['rest'])
sub = defaultdict(list)
for r in rows: sub[r['team']].append(r)
tm = sorted(sub); rng = np.random.default_rng(20261224); B = []
for _ in range(2000):
    mm = matched([r for i in rng.integers(0, len(tm), len(tm)) for r in sub[tm[i]]])
    if mm['top'] and mm['rest']: B.append(np.mean(mm['top']) - np.mean(mm['rest']))
loso = {}
for s in sorted({r['season'] for r in rows}):
    f = fit([r for r in rows if r['season'] != s]); loso[s] = round(float(f['OFF_top'] - f['OFF_rest']), 2)
tops = sorted((r for r in rows if r['OFF_top']), key=lambda r: r['ppd'] - r['ppd_prev'])[:3]
drop = {id(r) for r in tops}; f3 = fit([r for r in rows if id(r) not in drop])
out = {'decile_matched': {'n_top': len(m['top']), 'n_rest': len(m['rest']), 'top_excess_change': round(float(np.mean(m['top'])), 2),
                          'rest_excess_change': round(float(np.mean(m['rest'])), 2), 'D_top_minus_rest': round(float(D), 2),
                          'ci95': [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)]},
       'leave_one_season_out_D': loso,
       'drop_three_largest_top_drops': {'dropped_raw_changes': [round(r['ppd'] - r['ppd_prev'], 1) for r in tops],
                                        'D': round(float(f3['OFF_top'] - f3['OFF_rest']), 2)}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
