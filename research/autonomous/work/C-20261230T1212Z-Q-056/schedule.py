"""C-20261230T1212Z-Q-056: spread of FBS schedule strength (mean opponent ridge rating) per regular season 2016-2024 and
2026. Preregistered in preregistration.md. Imports games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py (not its
output). No team names written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20261230T1212Z-Q-056/schedule.py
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
S = list(range(2016, 2025)) + [2026]
def conf(s):
    assert s != 2025
    return {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
def stats(G, cf=None):
    r, _ = ridge(G, {}, 0.01); opp = defaultdict(list)
    for x in G: opp[x['home']].append(r[x['away']]); opp[x['away']].append(r[x['home']])
    ss = {t: float(np.mean(v)) for t, v in opp.items() if len(v) >= 6}
    out = {'teams': len(ss), 'sd_ss': float(np.std(list(ss.values()), ddof=1)), 'sd_rating': float(np.std([r[t] for t in ss], ddof=1))}
    if cf:
        by = defaultdict(list)
        for t, v in ss.items(): by[cf.get(t)].append(v)
        mu = np.mean(list(ss.values())); tot = sum((v - mu) ** 2 for v in ss.values()); bet = sum(len(v) * (np.mean(v) - mu) ** 2 for v in by.values())
        out['between_conference_share'] = float(bet / tot)
    return out
by = {}
for s in S:
    G = games(s); v = stats(G, conf(s)); v['ratio'] = v['sd_ss'] / v['sd_rating']; by[s] = {k: (round(x, 3) if isinstance(x, float) else x) for k, x in v.items()}
G = games(2026); rng = np.random.default_rng(20261230)
B = [stats([G[i] for i in rng.integers(0, len(G), len(G))])['sd_ss'] for _ in range(2000)]
ci = [round(float(np.percentile(B, 2.5)), 3), round(float(np.percentile(B, 97.5)), 3)]
ref = [by[s]['sd_ss'] for s in S[:-1]]; v = by[2026]['sd_ss']
out = {'by_season': by, 'sd_ss_2026': v, 'ci95_2026': ci, 'range_2016_2024': [min(ref), max(ref)],
       'preregistered_verdict': 'supported' if ci[0] > max(ref) else 'contradicted' if v <= max(ref) else 'inconclusive',
       'note': 'game bootstrap refits ratings with replacement, adding noise; interval indicative'}
(HERE / 'schedule.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
