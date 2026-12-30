"""Independent review of C-20261229T1608Z-Q-051 (desk B, 2026-12-30). Contrary check of evidence_against item 2
(schedule-unadjusted mismatches): define mismatches instead by the schedule-adjusted no-prior replay of
C-20261228T0412Z-Q-044 (season-to-date ridge, |predicted margin| >= 10, weeks 5-14), and recompute the 2026 excess
upset rate over pooled 2016-2024 overall, by favourite site and by week band, with a season-clustered bootstrap for the
pooled seasons. Regular season FBS-vs-FBS; 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261229T1608Z-Q-051/review.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\ndef run(s, with_prior):')[0]; assert "(HERE / 'predictability.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, S = g['games'], g['ridge'], g['S']
def run(s):
    G = games(s); out = []
    for w in sorted({x['week'] for x in G}):
        if not (5 <= w <= 14): continue
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            if abs(m) < 10: continue
            fav_home = m > 0
            out.append({'s': s, 'w': w, 'upset': int((x['margin'] > 0) != fav_home), 'fav_road': int(x['hfa'] == 1 and not fav_home), 'fav_home': int(x['hfa'] == 1 and fav_home)})
    return out
D = {s: run(s) for s in S}
U = lambda G: float(np.mean([x['upset'] for x in G])) if G else float('nan')
groups = {'all': lambda x: True, 'fav_road': lambda x: x['fav_road'], 'fav_home': lambda x: x['fav_home'], 'weeks_5_9': lambda x: x['w'] <= 9, 'weeks_10_14': lambda x: x['w'] >= 10}
late = D[2026]; ref = [s for s in S if s != 2026]
rng = np.random.default_rng(20261230); B = defaultdict(list)
for _ in range(2000):
    L = [late[i] for i in rng.integers(0, len(late), len(late))]
    P = [x for k in rng.integers(0, len(ref), len(ref)) for x in D[ref[k]]]
    for k, f in groups.items(): B[k].append(U([x for x in L if f(x)]) - U([x for x in P if f(x)]))
pooled = [x for s in ref for x in D[s]]
res = {k: {'n_2026': sum(1 for x in late if f(x)), 'U_2026': round(U([x for x in late if f(x)]), 3), 'U_pooled': round(U([x for x in pooled if f(x)]), 3),
           'excess': round(U([x for x in late if f(x)]) - U([x for x in pooled if f(x)]), 3),
           'ci95': [round(float(np.nanpercentile(B[k], 2.5)), 3), round(float(np.nanpercentile(B[k], 97.5)), 3)]} for k, f in groups.items()}
res['per_season_U_all'] = {s: round(U(D[s]), 3) for s in S}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
