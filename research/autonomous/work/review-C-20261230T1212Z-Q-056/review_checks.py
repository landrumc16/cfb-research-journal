"""Independent review check for C-20261230T1212Z-Q-056 (not part of the finding).
Rating-noise sensitivity: near-unpenalised ratings in a season with fewer cross-conference links carry more estimation
noise, which inflates the spread of mean opponent ratings. Recompute the finding's schedule-strength SD per season
with rating penalties 1.0 and 3.0 (finding 0.01), keeping its team filter, and the count of cross-conference games.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261230T1212Z-Q-056/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
import gzip
S = list(range(2016, 2025)) + [2026]; out = {}
for s in S:
    G = games(s); conf = {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
    opp = defaultdict(list)
    for x in G: opp[x['home']].append(x['away']); opp[x['away']].append(x['home'])
    d = {'cross_conference_games': sum(1 for x in G if conf.get(x['home']) != conf.get(x['away']) or conf.get(x['home']) == 'FBS Independents')}
    for lam in (0.01, 1.0, 3.0):
        r, _ = ridge(G, {}, lam)
        sos = [np.mean([r[o] for o in L]) for t, L in opp.items() if len(L) >= 6]
        d[f'sos_sd_pen{lam}'] = round(float(np.std(sos, ddof=1)), 3); d[f'rating_sd_pen{lam}'] = round(float(np.std(list(r.values()), ddof=1)), 3)
    out[s] = d
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out))
