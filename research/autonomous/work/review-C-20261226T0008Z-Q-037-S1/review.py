"""Independent review of C-20261226T0008Z-Q-037-S1 (desk B, 2026-12-26). Imports the finding's linescore parsing (not
its output step). Contrary check: is a smaller second-half margin simply what strong favourites show in any lopsided
game? Benchmark: 2026 same-conference FBS games where one team's leave-this-game-out season scoring margin per game
exceeds the other's by at least 14 points; H2 - H1 from that favourite's side. Also the finding's games split by the
same strength gap. Regular season; 2025 never opened. Run from repo root:
python3 -I research/autonomous/work/review-C-20261226T0008Z-Q-037-S1/review.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261226T0008Z-Q-037-S1/halves.py'
code = src.read_text().split('\nrows = [r for r in json.load(')[0]; assert "(HERE / 'halves.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
ls = g['ls']
rows = [r for r in json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
tot = defaultdict(lambda: [0, 0])
for r in rows: tot[r['team']][0] += r['pf'] - r['pa']; tot[r['team']][1] += 1
def loo(t, r): m, n = tot[t]; return (m - (r['pf'] - r['pa'])) / (n - 1) if n > 1 else None
def halves(r):
    L = ls.get(str(r['game_id']))
    if not L: return None
    mine = [k for k, v in L.items() if v.get('final') == r['pf']]; theirs = [k for k, v in L.items() if v.get('final') == r['pa']]
    if r['pf'] == r['pa'] or len(mine) != 1 or len(theirs) != 1 or mine[0] == theirs[0]: return None
    a, b = L[mine[0]], L[theirs[0]]
    if any(q not in s for s in (a, b) for q in (1, 2, 3, 4)): return None
    if any(sum(v for k, v in s.items() if isinstance(k, int)) != s['final'] for s in (a, b)): return None
    return (a[1] + a[2]) - (b[1] + b[2]), (a[3] + a[4]) - (b[3] + b[4])
POWER = g['POWER']
bench, pnp = [], []
opp_row = {(str(r['game_id']), r['team']): r for r in rows}
for r in rows:
    o = opp_row.get((str(r['game_id']), r['opp']))
    if not o: continue
    a, b = loo(r['team'], r), loo(r['opp'], o)
    if a is None or b is None: continue
    gap = a - b
    hv = halves(r)
    if hv is None: continue
    if r['team_conf'] == r['opp_conf'] and r['team_conf'] != 'FBS Independents' and gap >= 14: bench.append(hv[1] - hv[0])
    if r['team_conf'] in POWER and r['opp_conf'] not in POWER and 'Notre Dame' not in (r['team'], r['opp']): pnp.append((gap, hv[1] - hv[0]))
def ci(v):
    v = np.array(v); rng = np.random.default_rng(20261226); B = [rng.choice(v, len(v)).mean() for _ in range(2000)]
    return {'n': len(v), 'mean_D': round(float(v.mean()), 2), 'ci95': [round(float(np.percentile(B, 2.5)), 2), round(float(np.percentile(B, 97.5)), 2)]}
res = {'benchmark_same_conf_favourite_gap_ge_14': ci(bench),
       'power_nonpower_all': ci([d for _, d in pnp]), 'power_nonpower_gap_ge_14': ci([d for gp, d in pnp if gp >= 14]),
       'power_nonpower_gap_lt_14': ci([d for gp, d in pnp if gp < 14]), 'mean_strength_gap_power_nonpower': round(float(np.mean([gp for gp, _ in pnp])), 2)}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
