"""POST-HOC (not preregistered) check for C-20261224T0412Z-Q-029-S1: is the power-side residual in power-vs-G5 games
a gap-size (nonlinearity) effect? Compares favourite-side residuals in same-conference games with matching gap size.
Imports replay_gaps.py's row construction and calibration without its output step. 2017-2024 regular season.
Run from repo root: python3 -I research/autonomous/work/C-20261224T0412Z-Q-029-S1/posthoc_nonlinearity.py
"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; src = HERE / 'replay_gaps.py'
code = src.read_text().split('prim = block(4, 6)')[0]; assert 'write_text' not in code
g = {'__file__': str(src), '__name__': 'x'}; exec(compile(code, str(src), 'exec'), g)
rows = g['rows']; rng = np.random.default_rng(20261224)
def side(r, power_side):  # signed so that positive gap = favoured side; for power-vs-G5 use the power side
    sg = (1 if r['hp'] else -1) if power_side else (1 if r['gap'] >= 0 else -1)
    return sg * r['gap'], sg * r['res']
pv = [side(r, True) for r in rows if 4 <= r['w'] <= 14 and r['hc'] != r['ac'] and r['hp'] != r['ap']]
pv = [x for x in pv if x[0] > 0]
lo, hi = np.percentile([x[0] for x in pv], [10, 90])
same = [side(r, False) for r in rows if r['hc'] == r['ac'] and 4 <= r['w'] <= 14]
same_band = [x for x in same if lo <= x[0] <= hi]
pv_band = [x for x in pv if lo <= x[0] <= hi]
def ci(v):
    v = np.array(v); B = [np.mean(v[rng.integers(0, len(v), len(v))]) for _ in range(2000)]
    return [round(float(np.percentile(B, 2.5)), 2), round(float(np.percentile(B, 97.5)), 2)]
bands = {}
for a, b_ in ((0, 7), (7, 14), (14, 21), (21, 28), (28, 99)):
    s = [x[1] for x in same if a <= x[0] < b_]; p = [x[1] for x in pv if a <= x[0] < b_]
    bands[f'{a}-{b_}'] = {'same_conf_n': len(s), 'same_conf_fav_res': round(float(np.mean(s)), 2) if s else None,
                          'power_vs_g5_n': len(p), 'power_side_res': round(float(np.mean(p)), 2) if p else None}
out = {'label': 'post-hoc, not preregistered', 'gap_band_10_90_of_power_side': [round(float(lo), 1), round(float(hi), 1)],
       'same_conference_favourite_in_band': {'n': len(same_band), 'mean_res': round(float(np.mean([x[1] for x in same_band])), 2), 'ci95': ci([x[1] for x in same_band])},
       'power_vs_g5_power_side_in_band': {'n': len(pv_band), 'mean_res': round(float(np.mean([x[1] for x in pv_band])), 2), 'ci95': ci([x[1] for x in pv_band])},
       'by_gap_band': bands}
(HERE / 'posthoc_nonlinearity.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
