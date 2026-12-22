"""Independent review checks for C-20261222T1208Z-Q-003-S1 (not part of the finding).
 1. Selection: year-1 cost c1 for ALL new coaches (tenure year 1 at s, any status at s+1) against same-coach seasons,
    on two-season windows (s-1, s), so coaches who did not reach year 2 are included.
 2. Direct year-2 change: q_{s+1} ~ q_s + blue4_{s+1} + tenure on the finding's own windows (does the new staff's run
    defense gain more from year 1 to year 2 than continuing staffs, given the year-1 level?).
Team-clustered bootstrap, 2,000 reps, seed 20261222.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261222T1208Z-Q-003-S1/review_checks.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('r', ROOT / 'research/autonomous/work/C-20261222T1208Z-Q-003-S1/recovery.py')
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r); q3 = r.q3
T = {s: q3.defense_table(s) for s in range(2018, 2025)}
fnd = {(q3.canon(x['team']), x['season']): x for x in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']}
def blue4(t, s):
    cls = [(fnd.get((t, y)) or {}).get('recruiting') or {} for y in range(s - 3, s + 1)]
    if any(c.get('blue_chip_share') is None or not c.get('players') for c in cls): return None
    return 100 * sum(c['blue_chip_share'] * c['players'] for c in cls) / sum(c['players'] for c in cls)
co = lambda t, s: (fnd.get((t, s)) or {}).get('coaching') or {}
two = []
for s in range(2019, 2025):
    for t in T[s]:
        if t not in T[s - 1]: continue
        c0, c1 = co(t, s - 1), co(t, s)
        if not (c0.get('unambiguous_dominant_coach') and c1.get('unambiguous_dominant_coach')): continue
        if c1.get('consecutive_observed_seasons') == 1: ten = 1
        elif c1.get('same_dominant_coach_as_prior_season') is True: ten = 0
        else: continue
        b = blue4(t, s); q0, q1 = T[s - 1][t].get('def_rush_q'), T[s][t].get('def_rush_q')
        if None in (b, q0, q1): continue
        two.append({'team': t, 'y': q1, 'x': [q0, b, ten]})
win = r.build()
direct = [{'team': w['team'], 'y': w['v']['def_rush_q'][2], 'x': [w['v']['def_rush_q'][1], w['b_s1'], w['tenure']]} for w in win]
def fit(rs):
    X = np.c_[np.ones(len(rs)), [q['x'] for q in rs]]; return np.linalg.lstsq(X, np.array([q['y'] for q in rs], float), rcond=None)[0][3]
def boot(rs):
    by = defaultdict(list)
    for q in rs: by[q['team']].append(q)
    teams = sorted(by); rng = np.random.default_rng(20261222)
    B = [fit([q for i in rng.integers(0, len(teams), len(teams)) for q in by[teams[i]]]) for _ in range(2000)]
    return round(float(fit(rs)), 2), [round(float(np.percentile(B, p)), 2) for p in (2.5, 97.5)]
a, b = boot(two), boot(direct)
out = {'all_new_coaches_year1_cost': {'rows': len(two), 'new_coach_seasons': sum(q['x'][2] for q in two), 'coef': a[0], 'ci95': a[1]},
       'direct_year2_gain_given_year1': {'rows': len(direct), 'coef': b[0], 'ci95': b[1]}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
