"""Independent review check for C-20261219T0408Z-Q-014 (not part of the finding).
Alternate-game split: each team-season's eligible games sorted by date, odd-numbered games = half A, even = half B
(both >= 4 games), otherwise identical to the finding's residualisation and bootstrap. This removes within-season
drift and first-half/second-half schedule differences that the finding lists as a possible confound.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261219T0408Z-Q-014/review_checks.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261219T0408Z-Q-014/third_down.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def alt(s):
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if m.ok(r)]
    off = defaultdict(list)
    for r in rows: off[m.canon(r['team'])].append((r['date'], r['off']))
    out = {}
    for t, g in off.items():
        g.sort(key=lambda x: x[0]); A, B = g[0::2], g[1::2]
        if len(A) < 4 or len(B) < 4: continue
        def agg(gs):
            c = sum(o['third_conv'] for _, o in gs); a = sum(o['third'] for _, o in gs)
            return {'conv': c / a, 'att': a, 'early': sum(o['succ'] - o['third_conv'] for _, o in gs) / sum(o['plays'] - o['third'] for _, o in gs)}
        out[('off', t)] = {'A': agg(A), 'B': agg(B), 'full': agg(g)}
    return out
rows = [r for s in m.SEASONS for r in m.residualise(alt(s), 'off', s)]
r, ci = m.boot_r(rows, 'rA', 'rB'); rc, cic = m.boot_r(rows, 'eA', 'eB')
out = {'split': 'alternate games', 'team_seasons': len(rows), 'split_half_r_residual': r, 'ci95': ci,
       'split_half_r_early_down_proxy': rc, 'ci95_early': cic,
       'rule_applied': 'supported' if r >= .2 and ci[0] > 0 else 'mixed' if ci[0] > 0 else 'contradicted' if ci[1] < .2 else 'inconclusive'}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
