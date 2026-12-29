"""C-20261229T0808Z-Q-049-S1: late-season (weeks 10-14) departure from weeks 1-9 ridge ratings, 2016-2024 and 2026,
and by bowl-status label after week 9. Reuses games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py.
2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261229T0808Z-Q-049-S1/late_departure.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert '.write_text(' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]
def status(s):
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs']]
    W, L, R = defaultdict(int), defaultdict(int), defaultdict(int)
    for r in rows:
        if r['week'] <= 9: W[r['team']] += r['pf'] > r['pa']; L[r['team']] += r['pf'] < r['pa']
        else: R[r['team']] += 1
    return {t: ('eligible' if W[t] >= 6 else 'eliminated' if W[t] + R[t] < 6 else 'contending') for t in set(W) | set(R)}
def season(s):
    G = games(s); A = [x for x in G if x['week'] <= 9]; B = [x for x in G if 10 <= x['week'] <= 14]
    r, h = ridge(A, {}, 1.0); st = status(s); res, skip = [], 0
    for x in B:
        if x['home'] not in r or x['away'] not in r: skip += 1; continue
        e = x['margin'] - (h * x['hfa'] + r[x['home']] - r[x['away']])
        res.append({'w': x['week'], 'e': e, 'home': x['home'], 'away': x['away'], 'sh': st.get(x['home']), 'sa': st.get(x['away'])})
    return res, skip
D = {}; out = {'by_season': {}}
for s in S:
    res, skip = season(s); D[s] = res
    d = {'games': len(res), 'skipped': skip, 'MAR': round(float(np.mean([abs(q['e']) for q in res])), 3)}
    for lab in ('eliminated', 'contending', 'eligible'):
        side = [q['e'] for q in res if q['sh'] == lab] + [-q['e'] for q in res if q['sa'] == lab]
        ab = [abs(q['e']) for q in res if lab in (q['sh'], q['sa'])]
        d[lab] = {'team_games': len(side), 'mean_signed_residual': round(float(np.mean(side)), 3) if side else None, 'MAR_games_involving': round(float(np.mean(ab)), 3) if ab else None}
    out['by_season'][s] = d
bl = defaultdict(list)
for q in D[2026]: bl[q['w']].append(abs(q['e']))
bl = list(bl.values()); rng = np.random.default_rng(20261229)
B = [np.mean([v for k in rng.integers(0, len(bl), len(bl)) for v in bl[k]]) for _ in range(2000)]
ci = [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
ref = [out['by_season'][s]['MAR'] for s in S[:-1]]; hi = max(ref); v = out['by_season'][2026]['MAR']
out |= {'MAR_2026': v, 'ci95_MAR_2026': ci, 'range_MAR_2016_2024': [min(ref), hi],
        'preregistered_verdict': 'supported' if ci[0] > hi else 'contradicted' if v <= hi else 'inconclusive'}
(HERE / 'late_departure.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
