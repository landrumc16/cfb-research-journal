"""C-20261230T0008Z-Q-053: does regression to the mean explain why six-win-after-week-9 teams underperform their
weeks 1-9 ratings in weeks 10-14? Reuses games(), ridge() (Q-025-S1 replay) and status() (Q-049-S1). 2025 never
loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261230T0008Z-Q-053/regression.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T0808Z-Q-049-S1/late_departure.py'
code = src.read_text().split('\ndef season(s):')[0]; assert "(HERE / 'late_departure.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, status = g['games'], g['ridge'], g['status']
S = list(range(2016, 2025)) + [2026]
recs, rels = [], {}
for s in S:
    G = games(s); A = [x for x in G if x['week'] <= 9]; B = [x for x in G if 10 <= x['week'] <= 14]
    r, h = ridge(A, {}, 0.01)
    ro, _ = ridge([x for x in A if x['week'] % 2 == 1], {}, 0.01); re_, _ = ridge([x for x in A if x['week'] % 2 == 0], {}, 0.01)
    common = sorted(set(ro) & set(re_)); rh = float(np.corrcoef([ro[t] for t in common], [re_[t] for t in common])[0, 1])
    rel = 2 * rh / (1 + rh); rels[s] = {'r_half': round(rh, 3), 'rel': round(rel, 3), 'teams': len(common)}
    st = status(s)
    for x in B:
        if x['home'] not in r or x['away'] not in r: continue
        d = r[x['home']] - r[x['away']]; raw = x['margin'] - (h * x['hfa'] + d); reg = x['margin'] - (h * x['hfa'] + rel * d)
        for t, sg in ((x['home'], 1), (x['away'], -1)):
            recs.append({'s': s, 'team': t, 'grp': st.get(t), 'raw': sg * raw, 'reg': sg * reg})
def summ(R, seed=20261230):
    by = defaultdict(list)
    for q in R: by[(q['s'], q['team'])].append(q)
    k = list(by); rng = np.random.default_rng(seed); B = []
    for _ in range(2000):
        P = [q for i in rng.integers(0, len(k), len(k)) for q in by[k[i]]]; B.append((np.mean([q['raw'] for q in P]), np.mean([q['reg'] for q in P])))
    B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], 2.5)), 3), round(float(np.percentile(B[:, j], 97.5)), 3)]
    return {'team_games': len(R), 'E_raw': round(float(np.mean([q['raw'] for q in R])), 3), 'ci95_raw': ci(0), 'E_reg': round(float(np.mean([q['reg'] for q in R])), 3), 'ci95_reg': ci(1)}
pool = [q for q in recs if q['s'] != 2026]
groups = {grp: summ([q for q in pool if q['grp'] == grp]) for grp in ('eligible', 'contending', 'eliminated')}
e = groups['eligible']
verdict = 'supported' if e['ci95_raw'][1] < 0 and e['ci95_reg'][0] <= 0 <= e['ci95_reg'][1] else 'contradicted' if e['ci95_reg'][1] < 0 else 'inconclusive'
out = {'reliability_by_season': rels, 'pooled_2016_2024': groups, 'preregistered_verdict': verdict,
       'season_2026': {grp: summ([q for q in recs if q['s'] == 2026 and q['grp'] == grp]) for grp in ('eligible', 'contending', 'eliminated')}}
(HERE / 'regression.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
