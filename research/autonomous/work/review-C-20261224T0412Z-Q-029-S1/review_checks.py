"""Independent review checks for C-20261224T0412Z-Q-029-S1 (not part of the finding).
1. Which conferences the non-power side belongs to in the finding's power-vs-'Group of Five' selection (weeks 4-14).
2. Season-block bootstrap (resample whole seasons, refit the calibration) and power-team-clustered bootstrap for the
   weeks 4-14 and weeks 4-6 means; 2,000 reps, seed 20261224.
3. Weeks 4-14 mean with FBS independents removed from the non-power side.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261224T0412Z-Q-029-S1/review_checks.py
"""
import json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T0412Z-Q-029-S1/replay_gaps.py'
code = src.read_text().split('\nprim = block(4, 6)')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
rows, resid, pg, M = g['rows'], g['resid'], g['pg'], g['M']
# tag power team for clustering
for r in rows: pass
sel = pg(rows, 4, 14)
nonpower = Counter((rows[i]['ac'] if sg == 1 else rows[i]['hc']) for i, sg in sel)
def boot_blocks(lo, hi, key, skip_conf=()):
    groups = defaultdict(list)
    for i, r in enumerate(rows): groups[key(r)].append(i)
    ks = sorted(groups, key=str); rng = np.random.default_rng(20261224); B = []
    for _ in range(2000):
        idx = [i for k in rng.integers(0, len(ks), len(ks)) for i in groups[ks[k]]]; rs = [rows[i] for i in idx]
        _, res = resid(rs); s = [(i, sg) for i, sg in pg(rs, lo, hi) if (rs[i]['ac'] if sg == 1 else rs[i]['hc']) not in skip_conf]
        if s: B.append(M(rs, res, s))
    return [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)]
season = lambda r: r['s']
_, e = resid(rows)
ind = [(i, sg) for i, sg in sel if (rows[i]['ac'] if sg == 1 else rows[i]['hc']) != 'FBS Independents']
out = {'nonpower_side_conferences_weeks_4_14': dict(nonpower.most_common()),
       'season_block_ci95': {'weeks_4_14': boot_blocks(4, 14, season), 'weeks_4_6': boot_blocks(4, 6, season)},
       'weeks_4_14_without_independents': {'n': len(ind), 'M': round(M(rows, e, ind), 2),
                                           'season_block_ci95': boot_blocks(4, 14, season, ('FBS Independents',))}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
