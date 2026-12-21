"""Post-hoc (after the preregistered result; no verdict). percentPassingPPA in the returning files has extreme values
(e.g. -90, +3.9) because it is a ratio of returning to prior passing PPA with near-zero denominators. Re-runs the
preregistered comparison with ret_pass (a) clipped to [0, 100] percentage points and (b) replaced by its within-season
percentile rank; total returning production treated the same way for symmetry. Team-clustered bootstrap 2,000, seed
20261221. Run: python3 -I research/autonomous/work/C-20261221T0408Z-Q-002-S1/posthoc_robust.py
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q', HERE / 'qb_continuity.py'); q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
rs0 = q.build()
def variant(kind):
    rs = [dict(r) for r in rs0]
    if kind == 'clip':
        for r in rs: r['rp'] = min(100.0, max(0.0, r['rp'])); r['rt'] = min(100.0, max(0.0, r['rt']))
    else:
        by = defaultdict(list)
        for r in rs: by[r['s']].append(r)
        for s, g in by.items():
            for key in ('rp', 'rt'):
                o = np.argsort(np.argsort([r[key] for r in g]))
                for r, k in zip(g, o): r[key] = 100 * k / (len(g) - 1)
    pt = q.fit(rs); ci, _ = q.boot(rs)
    keep = ('c0', 'cT', 'cP', 'A_T', 'A_P', 'D', 'b_rt', 'b_rp')
    return {k: round(float(pt[k]), 3) for k in keep} | {'ci95_' + k: ci[k] for k in ('A_T', 'A_P', 'D', 'b_rp')}
extreme = sum(1 for r in rs0 if r['rp'] < 0 or r['rp'] > 100)
out = {'note': 'post-hoc', 'rows': len(rs0), 'rows_with_ret_pass_outside_0_100': extreme,
       'ret_pass_min_max': [round(min(r['rp'] for r in rs0), 1), round(max(r['rp'] for r in rs0), 1)],
       'clipped_0_100': variant('clip'), 'within_season_rank': variant('rank')}
(HERE / 'posthoc_robust.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
