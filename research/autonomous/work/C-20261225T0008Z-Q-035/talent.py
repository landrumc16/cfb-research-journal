"""C-20261225T0008Z-Q-035: net return-TD points per game vs four-class blue-chip share beyond power membership,
FBS regular seasons 2019-2024. Reuses Q-032's season() for ret_td and fg_poe; 2025 never opened. Preregistered.
Run from the repository root: python3 -I research/autonomous/work/C-20261225T0008Z-Q-035/talent.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1225Z-Q-032/persistence.py'
code = src.read_text().split('\nS = {s: season(s)')[0]
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
SEASONS = range(2019, 2025)
ST = {s: g['season'](s)[0] for s in SEASONS}
games = {}
for s in SEASONS:
    n = defaultdict(int)
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] == 'regular' and r['team_fbs']: n[r['team']] += 1
    games[s] = n
raw = {s: json.load(open(ROOT / f'data/knowledge/acquired/special_teams_plays-{s}.json'))['data'] for s in SEASONS}
fnd = {(r['team'], r['season']): r for r in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']}
def blue4(t, s):
    cls = [((fnd.get((t, y)) or {}).get('recruiting') or {}) for y in range(s - 3, s + 1)]
    if any(c.get('blue_chip_share') is None or not c.get('players') for c in cls): return None
    return 100 * sum(c['blue_chip_share'] * c['players'] for c in cls) / sum(c['players'] for c in cls)
power = {}
for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records']:
    if r['season'] in SEASONS: power[(r['season'], r['home'])] = int(bool(r['home_power'])); power[(r['season'], r['away'])] = int(bool(r['away_power']))
rows, drops = [], defaultdict(int)
for s in SEASONS:
    for t, d in ST[s].items():
        b = blue4(t, s); p = power.get((s, t))
        if b is None: drops['no_blue4'] += 1; continue
        if p is None: drops['no_power_flag'] += 1; continue
        x = raw[s][t]; gm = games[s][t]
        rows.append({'team': t, 's': s, 'ret_td': d['ret_td'], 'fg_poe': d['fg_poe'], 'power': p, 'b4': b,
                     'ret_for': 7 * (x['kickoff_return_td'] + x['punt_return_td']) / gm,
                     'ret_against': 7 * (x['kickoff_return_td_allowed'] + x['punt_return_td_allowed'] + x['fg_block_td_allowed']) / gm})
sd = float(np.std([r['b4'] for r in rows])); mu = float(np.mean([r['b4'] for r in rows]))
for r in rows: r['b4sd'] = (r['b4'] - mu) / sd
def fit(rs, y, with_power=True):
    ss = sorted({r['s'] for r in rs})
    X = np.array([[1] + ([r['power']] if with_power else []) + [r['b4sd']] + [int(r['s'] == k) for k in ss[1:]] for r in rs], float)
    b = np.linalg.lstsq(X, np.array([r[y] for r in rs], float), rcond=None)[0]
    return b[2] if with_power else b[1]
by = defaultdict(list)
for r in rows: by[r['team']].append(r)
tm = sorted(by)
def est(y, with_power=True):
    rng = np.random.default_rng(20261225)
    B = [fit([r for i in rng.integers(0, len(tm), len(tm)) for r in by[tm[i]]], y, with_power) for _ in range(2000)]
    return {'coef_per_sd': round(float(fit(rows, y, with_power)), 4), 'ci95': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]}
prim = est('ret_td'); lo, hi = prim['ci95']
verdict = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
out = {'team_seasons': len(rows), 'teams': len(tm), 'drops': dict(drops), 'blue4_mean_pct': round(mu, 2), 'blue4_sd_pct': round(sd, 2),
       'mean_ret_td_by_power': {k: round(float(np.mean([r['ret_td'] for r in rows if r['power'] == k])), 3) for k in (0, 1)},
       'primary_ret_td': prim, 'preregistered_verdict': verdict,
       'secondary': {'ret_for': est('ret_for'), 'ret_against': est('ret_against'), 'fg_poe_comparison': est('fg_poe'),
                     'ret_td_without_power': est('ret_td', False),
                     'corr_blue4_power': round(float(np.corrcoef([r['b4'] for r in rows], [r['power'] for r in rows])[0, 1]), 3)}}
(HERE / 'talent.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
