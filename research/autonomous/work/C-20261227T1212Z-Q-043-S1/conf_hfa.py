"""C-20261227T1212Z-Q-043-S1: FBS home edge within conference vs non-conference games, per regular season 2016-2024
and 2026, and the 2021-2026 trend in the conference-game edge. Preregistered in preregistration.md. Imports games()
from C-20261223T1608Z-Q-025-S1/replay.py (not its output). 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20261227T1212Z-Q-043-S1/conf_hfa.py
"""
import gzip, json, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games = g['games']
S = list(range(2016, 2025)) + [2026]; TREND = [2021, 2022, 2023, 2024, 2026]
def conf(s):
    assert s != 2025
    return {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
def fit(G):
    teams = sorted({x['home'] for x in G} | {x['away'] for x in G}); ix = {t: i for i, t in enumerate(teams)}; n = len(teams)
    X = np.zeros((len(G) + n, n + 2)); y = np.zeros(len(G) + n)
    for k, x in enumerate(G):
        X[k, ix[x['home']]] = 1; X[k, ix[x['away']]] = -1; X[k, n] = x['hfa'] * x['conf']; X[k, n + 1] = x['hfa'] * (1 - x['conf']); y[k] = x['margin']
    for t in teams: X[len(G) + ix[t], ix[t]] = 1.0  # ridge penalty 1.0 on ratings toward 0
    b = np.linalg.lstsq(X, y, rcond=None)[0]; return float(b[n]), float(b[n + 1])
data = {}
for s in S:
    c = conf(s); G = games(s)
    for x in G: x['conf'] = int(c.get(x['home']) is not None and c.get(x['home']) == c.get(x['away']) and c.get(x['home']) != 'FBS Independents')
    data[s] = G
pt = {s: fit(data[s]) for s in S}
rng = np.random.default_rng(20261227); BS = {s: [] for s in S}
for _ in range(2000):
    for s in S:
        G = data[s]; BS[s].append(fit([G[i] for i in rng.integers(0, len(G), len(G))]))
slope = lambda vals: float(np.polyfit(TREND, vals, 1)[0])
sc = [slope([BS[s][k][0] for s in TREND]) for k in range(2000)]; sn = [slope([BS[s][k][1] for s in TREND]) for k in range(2000)]
ci = lambda v: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]
early, late = [2016, 2017, 2018, 2019, 2020], TREND
dm = [np.mean([BS[s][k][0] for s in late]) - np.mean([BS[s][k][0] for s in early]) for k in range(2000)]
out = {'by_season': {s: {'games': len(data[s]), 'conf_home_games': sum(x['hfa'] * x['conf'] for x in data[s]), 'nonconf_home_games': sum(x['hfa'] * (1 - x['conf']) for x in data[s]),
                         'h_conf': round(pt[s][0], 2), 'ci95_h_conf': ci([b[0] for b in BS[s]]), 'h_non': round(pt[s][1], 2), 'ci95_h_non': ci([b[1] for b in BS[s]])} for s in S},
       'primary_slope_h_conf_2021_2026': {'slope_per_season': round(slope([pt[s][0] for s in TREND]), 3), 'ci95': ci(sc)},
       'secondary_slope_h_non_2021_2026': {'slope_per_season': round(slope([pt[s][1] for s in TREND]), 3), 'ci95': ci(sn)},
       'secondary_h_conf_mean_2021_2026_minus_2016_2020': {'diff': round(float(np.mean([pt[s][0] for s in late]) - np.mean([pt[s][0] for s in early])), 2), 'ci95': ci(dm)}}
lo, hi = out['primary_slope_h_conf_2021_2026']['ci95']
out['preregistered_verdict'] = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
(HERE / 'conf_hfa.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
