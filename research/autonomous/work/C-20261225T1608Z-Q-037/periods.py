"""C-20261225T1608Z-Q-037: power-side residual against non-power opponents (v8 replay gaps, weeks 4-14) in 2017-2020
vs 2022-2024, 2021 separate. Reuses Q-033's st_gap.py rows, calibration and selection. Regular season; 2025 never
opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261225T1608Z-Q-037/periods.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]
assert '.write_text(' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, calib, G5 = g['rows'], g['calib'], g['G5']
EARLY, LATE = range(2017, 2021), range(2022, 2025)
def side(rs, e, seasons, g5=False):
    out = []
    for i, r in enumerate(rs):
        if r['s'] not in seasons or not (4 <= r['w'] <= 14) or r['hc'] == r['ac'] or r['hp'] == r['ap']: continue
        sg = 1 if r['hp'] else -1
        if g5 and (r['ac'] if sg == 1 else r['hc']) not in G5: continue
        out.append(sg * e[i])
    return np.array(out)
e = calib(rows)
def boot_within(a, b, seed=20261225):
    rng = np.random.default_rng(seed)
    B = [rng.choice(b, len(b)).mean() - rng.choice(a, len(a)).mean() for _ in range(2000)]
    return [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)]
def summary(g5=False):
    a, b = side(rows, e, EARLY, g5), side(rows, e, LATE, g5)
    return {'n_2017_2020': len(a), 'M_2017_2020': round(float(a.mean()), 2), 'n_2022_2024': len(b), 'M_2022_2024': round(float(b.mean()), 2),
            'D': round(float(b.mean() - a.mean()), 2), 'ci95_D': boot_within(a, b)}
prim = summary(); lo, hi = prim['ci95_D']
verdict = 'supported' if (lo > 0 or hi < 0) else 'contradicted' if (lo >= -2 and hi <= 2) else 'inconclusive'
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
ss = sorted(by); rng = np.random.default_rng(20261226); SB = []
for _ in range(2000):
    pick = [ss[k] for k in rng.integers(0, len(ss), len(ss))]
    rs = [r for s in pick for r in by[s]]; ee = calib(rs); a, b = side(rs, ee, EARLY), side(rs, ee, LATE)
    if len(a) and len(b): SB.append(b.mean() - a.mean())
def sep():
    out = {}
    for name, S in (('2017_2020', EARLY), ('2022_2024', LATE)):
        rs = [r for r in rows if r['s'] in S]; ee = calib(rs); v = side(rs, ee, S); out[name] = round(float(v.mean()), 2)
    out['D'] = round(out['2022_2024'] - out['2017_2020'], 2); return out
m2021 = side(rows, e, [2021])
out = {'primary': prim, 'preregistered_verdict': verdict,
       'secondary': {'M_2021': {'n': len(m2021), 'M': round(float(m2021.mean()), 2) if len(m2021) else None},
                     'group_of_five_only': summary(True),
                     'calibration_refit_within_period': sep(),
                     'season_block_ci95_D': [round(float(np.percentile(SB, q)), 2) for q in (2.5, 97.5)] if SB else None,
                     'season_block_valid_reps': len(SB),
                     'M_by_season': {s: {'n': len(side(rows, e, [s])), 'M': round(float(side(rows, e, [s]).mean()), 2) if len(side(rows, e, [s])) else None} for s in ss}}}
(HERE / 'periods.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
