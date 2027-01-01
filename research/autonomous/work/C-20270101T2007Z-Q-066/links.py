"""C-20270101T2007Z-Q-066: early (weeks 1-4) cross-conference FBS-vs-FBS links and no-prior replay Brier in weeks 5-8,
2016-2024 and 2026. 2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20270101T2007Z-Q-066/links.py
"""
import gzip, json
from pathlib import Path
import numpy as np
def _rank(v):
    v = np.asarray(v, float); o = np.argsort(v, kind='stable'); r = np.empty(len(v)); r[o] = np.arange(len(v))
    for u in np.unique(v): r[v == u] = r[v == u].mean()  # average ranks for ties
    return r
def spearmanr(x, y): return (float(np.corrcoef(_rank(x), _rank(y))[0, 1]),)
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
S = list(range(2016, 2025)) + [2026]; FULL = [s for s in S if s != 2020]
def conf(s):
    assert s != 2025
    c = {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
    return {t: (f'IND:{t}' if 'indep' in (v or '').lower() else v) for t, v in c.items()}
def season(s):
    G = games(s); cf = conf(s); cross = lambda x: cf[x['home']] != cf[x['away']]
    early = [x for x in G if 1 <= x['week'] <= 4]
    L = sum(cross(x) for x in early)
    pairs = {tuple(sorted((cf[x['home']], cf[x['away']]))) for x in early if cross(x)}
    P = []
    for w in range(5, 9):  # no-prior replay, as in C-20261228T0412Z-Q-044
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            P.append(((Phi(m / 16) - int(x['margin'] > 0)) ** 2, cross(x)))
    b = lambda q: round(float(np.mean(q)), 4) if q else None
    return {'early_games': len(early), 'early_cross': int(L), 'early_cross_share': round(L / len(early), 4),
            'early_conf_pairs': len(pairs), 'conferences': len({v for v in cf.values()}),
            'games_w5_8': len(P), 'brier_w5_8': b([e for e, _ in P]),
            'brier_w5_8_cross': b([e for e, c in P if c]), 'brier_w5_8_same': b([e for e, c in P if not c]),
            'cross_w5_8': sum(c for _, c in P)}
by = {s: season(s) for s in S}
def rho(ss):
    x = [by[s]['early_cross'] for s in ss]; y = [by[s]['brier_w5_8'] for s in ss]
    return round(float(spearmanr(x, y)[0]), 4)
rng = np.random.default_rng(20270101); x = np.array([by[s]['early_cross'] for s in FULL]); y = np.array([by[s]['brier_w5_8'] for s in FULL])
r0 = rho(FULL); perm = [spearmanr(x, rng.permutation(y))[0] for _ in range(10000)]
rank = sorted(FULL, key=lambda s: by[s]['early_cross']).index(2026) + 1
a, b2 = rank == 1 and r0 <= -0.5, rank > 3 or r0 >= 0
out = {'by_season': by, 'rank_2026_lowest_early_cross_of_9_full': rank,
       'rank_2026_lowest_early_share_of_9_full': sorted(FULL, key=lambda s: by[s]['early_cross_share']).index(2026) + 1,
       'rank_2026_worst_brier_w5_8_of_10': sorted(S, key=lambda s: -by[s]['brier_w5_8']).index(2026) + 1,
       'spearman_full9': r0, 'perm_p_one_sided_le': round(float(np.mean(np.array(perm) <= r0)), 4),
       'spearman_with_2020': rho(S), 'spearman_full_without_2026': rho([s for s in FULL if s != 2026]),
       'preregistered_verdict': 'supported' if a else 'contradicted' if b2 else 'inconclusive'}
(HERE / 'links.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
