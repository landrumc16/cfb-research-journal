"""C-20261225T0412Z-Q-034: does the power-side residual vs Group of Five (v8 replay gaps, weeks 4-14, 2017-2024) differ
by the power team's site? Preregistered in preregistration.md. Imports C-20261224T1608Z-Q-033/st_gap.py's rows,
calibration and selection (not its output). Regular season only; 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261225T0412Z-Q-034/site.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]; assert "(HERE / 'st_gap.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, calib, select, tg = g['rows'], g['calib'], g['select'], g['tg']
gid_of = {}
for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records']:
    if 2017 <= r['season'] <= 2024: gid_of[(r['season'], r['home'], r['away'], r['week'])] = str(r['game_id'])
for r in rows:
    gid = gid_of[(r['s'], r['home'], r['away'], r['w'])]; r['home_site'] = tg[(r['s'], gid, r['home'])]['site']
def split(rs, g5_only):
    e = calib(rs); grp = defaultdict(list)
    for i, sg, _, _ in select(rs, g5_only):
        r = rs[i]; site = 'neutral' if r['home_site'] == 'neutral' else ('home' if sg == 1 else 'away')
        grp[site].append(sg * e[i])
    return grp
def stat(rs, g5_only):
    grp = split(rs, g5_only); m = {k: float(np.mean(v)) for k, v in grp.items() if v}
    return m, {k: len(v) for k, v in grp.items()}
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
seasons = sorted(by)
def block(g5_only):
    m, n = stat(rows, g5_only); rng = np.random.default_rng(20261225); B = defaultdict(list)
    for _ in range(2000):
        bm, _ = stat([r for k in rng.integers(0, len(seasons), len(seasons)) for r in by[seasons[k]]], g5_only)
        for k, v in bm.items(): B[k].append(v)
        if 'home' in bm and 'away' in bm: B['D_home_minus_away'].append(bm['home'] - bm['away'])
    ci = {k: [round(float(np.percentile(v, 2.5)), 2), round(float(np.percentile(v, 97.5)), 2)] for k, v in B.items()}
    return {'n': n, 'M': {k: round(v, 2) for k, v in m.items()}, 'D_home_minus_away': round(m['home'] - m['away'], 2) if 'home' in m and 'away' in m else None, 'ci95': ci}
prim = block(True)
if prim['n'].get('away', 0) < 10: verdict = 'suspended'
else:
    lo, hi = prim['ci95']['D_home_minus_away']; verdict = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
X = np.c_[np.ones(len(rows)), [r['gap'] for r in rows], [1.0 if r['home_site'] == 'home' else 0.0 for r in rows]]
y = np.array([r['margin'] for r in rows], float); b = np.linalg.lstsq(X, y, rcond=None)[0]
rng = np.random.default_rng(20261225); Bc = []
for _ in range(2000):
    idx = [i for k in rng.integers(0, len(seasons), len(seasons)) for i, r in enumerate(rows) if r['s'] == seasons[k]]
    Bc.append(np.linalg.lstsq(X[idx], y[idx], rcond=None)[0][2])
out = {'n_rows': len(rows), 'n_neutral_rows': sum(r['home_site'] == 'neutral' for r in rows),
       'primary_g5': prim, 'preregistered_verdict': verdict, 'secondary_all_nonpower': block(False),
       'secondary_c_home_indicator_all_games': {'a': round(float(b[0]), 2), 'b_gap': round(float(b[1]), 3), 'c_home': round(float(b[2]), 2),
                                                'ci95_c': [round(float(np.percentile(Bc, 2.5)), 2), round(float(np.percentile(Bc, 97.5)), 2)]}}
(HERE / 'site.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
