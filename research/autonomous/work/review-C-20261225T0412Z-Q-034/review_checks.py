"""Independent review check for C-20261225T0412Z-Q-034 (not part of the finding).
Is the home residual specific to Group of Five visitors? Using the same calibration as Q-033/Q-034 (st_gap.py rows),
compare the home team's mean residual in weeks 4-14 cross-conference games: power home vs Group of Five visitor,
power home vs power visitor, Group of Five home vs Group of Five visitor. Season-block bootstrap, 2,000 reps,
seed 20261226.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261225T0412Z-Q-034/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]
assert '.write_text(' not in code
code = code.replace("'home': r['home'], 'away': r['away'],", "'home': r['home'], 'away': r['away'], 'neutral': h['site'] == 'neutral',", 1)
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
rows, calib, G5 = g['rows'], g['calib'], g['G5']
def groups(rs, e):
    out = defaultdict(list)
    for i, r in enumerate(rs):
        if not (4 <= r['w'] <= 14) or r['hc'] == r['ac'] or r['neutral']: continue
        hg, ag = ('P' if r['hp'] else ('G' if r['hc'] in G5 else 'O')), ('P' if r['ap'] else ('G' if r['ac'] in G5 else 'O'))
        out[f'{hg}_home_vs_{ag}'].append(e[i])
    return out
e = calib(rows); base = groups(rows, e)
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
ss = sorted(by); rng = np.random.default_rng(20261226); B = defaultdict(list)
for _ in range(2000):
    rs = [r for k in rng.integers(0, len(ss), len(ss)) for r in by[ss[k]]]
    for k, v in groups(rs, calib(rs)).items(): B[k].append(np.mean(v))
keep = ['P_home_vs_G', 'P_home_vs_P', 'G_home_vs_G', 'G_home_vs_P']
out = {k: {'n': len(base[k]), 'mean_home_residual': round(float(np.mean(base[k])), 2),
           'ci95': [round(float(np.percentile(B[k], q)), 2) for q in (2.5, 97.5)]} for k in keep if base.get(k)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
