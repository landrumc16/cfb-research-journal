"""Independent review of C-20261226T0808Z-Q-039 (desk B, 2026-12-26). Imports the finding's code (not its output step)
and re-evaluates the primary with two alternative returning-production codings: unclipped percentPPA, and the team's
within-season percentile rank of percentPPA (robust to the extreme values). Same joint bootstrap. Regular season;
2025 never opened. Run from repo root: python3 -I research/autonomous/work/review-C-20261226T0808Z-Q-039/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261226T0808Z-Q-039/returning.py'
code = src.read_text().split('\nprim = block(')[0]; assert "(HERE / 'returning.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
R, ret, split, evaluate, joint = g['R'], g['ret'], g['split'], g['evaluate'], g['joint']
raw = lambda t, s: (ret[s].get(t) or {}).get('percentPPA')
rank = {}
for s, d in ret.items():
    vals = sorted(v['percentPPA'] for v in d.values() if v.get('percentPPA') is not None)
    for t, v in d.items():
        if v.get('percentPPA') is not None: rank[(t, s)] = float(np.searchsorted(vals, v['percentPPA'], side='right')) / len(vals)
res = {}
for name, f in (('unclipped', lambda r: 100 * (raw(r['home'], r['s']) - raw(r['away'], r['s']))),
                ('percentile_rank', lambda r: 100 * (rank[(r['home'], r['s'])] - rank[(r['away'], r['s'])]))):
    for r in R: r['R'] = f(r)
    tr, te = split((4, 5, 6)); dm, db, c, mae0 = evaluate(tr, te, ['gap'], 'R'); j = joint(tr, te, ['gap'], 'R')
    res[name] = {'n_train': len(tr), 'n_test': len(te), 'dMAE': round(dm, 4), 'joint_ci95_dMAE': j[0], 'dBrier': round(db, 4), 'coef_per_10pp': round(c, 3)}
res['extreme_values'] = {'n_team_seasons_outside_0_1': sum(1 for s, d in ret.items() for v in d.values() if v.get('percentPPA') is not None and not 0 <= v['percentPPA'] <= 1)}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
