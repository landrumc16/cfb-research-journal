"""C-20261229T1215Z-Q-050: association of second-half departures from first-half ratings with blue-chip talent and
power membership, 2019-2024 and 2026 regular seasons. Preregistered in preregistration.md. Imports games() and ridge()
from C-20261223T1608Z-Q-025-S1/replay.py (not its output). No team names are written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20261229T1215Z-Q-050/departures.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2019, 2025)) + [2026]
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'UL Monroe': 'ULM', 'Sam Houston': 'Sam Houston State'}
fnd = {(r['team'], r['season']): r for r in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']}
def blue4(t, s):
    t = ALIAS.get(t, t); cls = [((fnd.get((t, y)) or {}).get('recruiting') or {}) for y in range(s - 3, s + 1)]
    if any(c.get('blue_chip_share') is None or not c.get('players') for c in cls): return None
    return 100 * sum(c['blue_chip_share'] * c['players'] for c in cls) / sum(c['players'] for c in cls)
power = {}
for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records']:
    if r['season'] in S: power[(r['season'], r['home'])] = int(bool(r['home_power'])); power[(r['season'], r['away'])] = int(bool(r['away_power']))
rows, drops = [], defaultdict(int)
for s in S:
    G = games(s); A = [x for x in G if x['week'] <= 7]; B = [x for x in G if 8 <= x['week'] <= 14]
    r, h = ridge(A, {}, 1.0); res = defaultdict(list); na = defaultdict(int)
    for x in A: na[x['home']] += 1; na[x['away']] += 1
    for x in B:
        if x['home'] in r and x['away'] in r:
            e = x['margin'] - (h * x['hfa'] + r[x['home']] - r[x['away']]); res[x['home']].append(e); res[x['away']].append(-e)
    for t, v in res.items():
        if na[t] < 3 or len(v) < 3: drops['few_games'] += 1; continue
        b = blue4(t, s); p = power.get((s, t))
        if b is None: drops['no_blue4'] += 1; continue
        if p is None: drops['no_power_flag'] += 1; continue
        rows.append({'s': s, 'team': f'{s}-{len(rows)}', 'tkey': t, 'D': float(np.mean(v)), 'b4': b, 'power': p, 'r1': float(r[t])})
for s in S:
    sub = [x for x in rows if x['s'] == s]; mu, sd = np.mean([x['b4'] for x in sub]), np.std([x['b4'] for x in sub])
    for x in sub: x['b4z'] = (x['b4'] - mu) / sd
def fit(rs, fe):
    ss = sorted({x['s'] for x in rs})
    X = np.array([[1, x['b4z'], x['power'], x['r1']] + ([int(x['s'] == k) for k in ss[1:]] if fe else []) for x in rs], float)
    return np.linalg.lstsq(X, np.array([x['D'] for x in rs]), rcond=None)[0][1:3]
def boot(rs, fe):
    by = defaultdict(list)
    for x in rs: by[x['tkey']].append(x)
    k = sorted(by); rng = np.random.default_rng(20261229); B = []
    for _ in range(2000): B.append(fit([x for i in rng.integers(0, len(k), len(k)) for x in by[k[i]]], fe))
    B = np.array(B); return [[round(float(np.percentile(B[:, j], q)), 3) for q in (2.5, 97.5)] for j in (0, 1)]
r26 = [x for x in rows if x['s'] == 2026]; pool = [x for x in rows if x['s'] != 2026]
b26 = fit(r26, False); c26 = boot(r26, False); bp = fit(pool, True); cp = boot(pool, True)
lo, hi = c26[0]
out = {'n_2026': len(r26), 'n_2019_2024': len(pool), 'drops': dict(drops),
       'primary_2026': {'blue4_coef_per_sd': round(float(b26[0]), 3), 'ci95': c26[0], 'power_coef': round(float(b26[1]), 3), 'ci95_power': c26[1]},
       'secondary_pooled_2019_2024_season_fe': {'blue4_coef_per_sd': round(float(bp[0]), 3), 'ci95': cp[0], 'power_coef': round(float(bp[1]), 3), 'ci95_power': cp[1]},
       'sd_departure_by_season': {s: round(float(np.std([x['D'] for x in rows if x['s'] == s], ddof=1)), 2) for s in S},
       'preregistered_verdict': 'supported' if (lo > 0 or hi < 0) else 'contradicted' if (lo >= -0.75 and hi <= 0.75) else 'inconclusive'}
(HERE / 'departures.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
