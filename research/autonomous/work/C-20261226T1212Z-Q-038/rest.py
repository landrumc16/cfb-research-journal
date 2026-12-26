"""C-20261226T1212Z-Q-038: is the residual against the v8 replay's calibrated gap related to the rest-day difference?
Preregistered in preregistration.md. Imports C-20261224T1608Z-Q-033/st_gap.py rows and calibration (not its output).
Regular season 2017-2024, weeks 4-14; 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261226T1212Z-Q-038/rest.py
"""
import gzip, json
from collections import defaultdict, Counter
from datetime import datetime
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]; assert "(HERE / 'st_gap.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, calib = g['rows'], g['calib']
gid_of = {}
for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records']:
    if 2017 <= r['season'] <= 2024: gid_of[(r['season'], r['home'], r['away'], r['week'])] = str(r['game_id'])
rest = {}
for s in range(2017, 2025):
    assert s != 2025
    sched = defaultdict(list)
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] == 'regular' and r['team_fbs']:
            sched[r['team']].append((datetime.fromisoformat(r['date'].replace('Z', '+00:00')), str(r['game_id'])))
    for t, L in sched.items():
        L.sort()
        for (d0, _), (d1, gid) in zip(L, L[1:]): rest[(s, gid, t)] = round((d1 - d0).total_seconds() / 86400)
cat = lambda d: 'short' if d < 6 else 'bye' if d >= 13 else 'normal'
for r in rows:
    gid = gid_of[(r['s'], r['home'], r['away'], r['w'])]
    r['rh'], r['ra'] = rest.get((r['s'], gid, r['home'])), rest.get((r['s'], gid, r['away']))
def analyse(rs):
    e = calib(rs); idx = [i for i, r in enumerate(rs) if 4 <= r['w'] <= 14 and r['rh'] is not None and r['ra'] is not None]
    R = np.array([max(-14, min(14, rs[i]['rh'] - rs[i]['ra'])) for i in idx], float); E = np.array([e[i] for i in idx])
    b = np.linalg.lstsq(np.c_[np.ones(len(R)), R], E, rcond=None)[0]
    bye, short = [], []
    for i in idx:
        ch, ca = cat(rs[i]['rh']), cat(rs[i]['ra'])
        if {ch, ca} == {'bye', 'normal'}: bye.append(e[i] if ch == 'bye' else -e[i])
        if {ch, ca} == {'short', 'normal'}: short.append(e[i] if ch == 'short' else -e[i])
    return {'n': len(idx), 'coef_per_7_days': float(b[1] * 7), 'bye_vs_normal_rested_side': float(np.mean(bye)) if bye else None, 'n_bye_vs_normal': len(bye),
            'short_vs_normal_short_side': float(np.mean(short)) if short else None, 'n_short_vs_normal': len(short)}, idx
base, idx = analyse(rows)
pairs = Counter(tuple(sorted((cat(rows[i]['rh']), cat(rows[i]['ra'])))) for i in idx)
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
ss = sorted(by); rng = np.random.default_rng(20261226); B = defaultdict(list)
for _ in range(2000):
    a, _ = analyse([r for k in rng.integers(0, len(ss), len(ss)) for r in by[ss[k]]])
    for k, v in a.items():
        if isinstance(v, float): B[k].append(v)
ci = {k: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)] for k, v in B.items()}
lo, hi = ci['coef_per_7_days']
out = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in base.items()} | {'ci95': ci, 'category_pairs': {'+'.join(k): v for k, v in sorted(pairs.items())},
       'preregistered_verdict': 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive',
       'rest_days_missing_in_weeks_4_14': sum(1 for r in rows if 4 <= r['w'] <= 14 and (r['rh'] is None or r['ra'] is None))}
(HERE / 'rest.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
