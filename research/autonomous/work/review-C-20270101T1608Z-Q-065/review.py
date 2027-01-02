"""Desk B contrary checks for C-20270101T1608Z-Q-065 (early-season informativeness). 2025 never loaded.
Imports games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py (code, not output). No team names written.
Run from the repository root: python3 -I research/autonomous/work/review-C-20270101T1608Z-Q-065/review.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]
def rk(v):
    v = np.asarray(v, float); o = np.argsort(v, kind='stable'); r = np.empty(len(v)); r[o] = np.arange(len(v)); return r
def cnt(gs):
    c = defaultdict(int)
    for x in gs: c[x['home']] += 1; c[x['away']] += 1
    return c
def corr(G, e, l, lam=1.0):
    E = [x for x in G if e[0] <= x['week'] <= e[1]]; L = [x for x in G if l[0] <= x['week'] <= l[1]]
    ce, cl = cnt(E), cnt(L); keep = sorted(t for t in ce if ce[t] >= 2 and cl.get(t, 0) >= 2)
    a, _ = ridge(E, {}, lam); b, _ = ridge(L, {}, lam)
    x = np.array([a[t] for t in keep]); y = np.array([b[t] for t in keep])
    return {'r': round(float(np.corrcoef(x, y)[0, 1]), 4), 'spearman': round(float(np.corrcoef(rk(x), rk(y))[0, 1]), 4),
            'teams': len(keep), 'late_games_per_team': round(float(np.mean([cl[t] for t in keep])), 3)}
def late_split(G, lam=1.0):  # reliability of the late window: odd weeks vs even weeks within weeks 10-14
    O = [x for x in G if 10 <= x['week'] <= 14 and x['week'] % 2]; V = [x for x in G if 10 <= x['week'] <= 14 and not x['week'] % 2]
    co, cv = cnt(O), cnt(V); keep = sorted(t for t in co if co[t] >= 1 and cv.get(t, 0) >= 1)
    a, _ = ridge(O, {}, lam); b, _ = ridge(V, {}, lam)
    return round(float(np.corrcoef([a[t] for t in keep], [b[t] for t in keep])[0, 1]), 4)
W = {'w1_4_vs_w10_14': ((1, 4), (10, 14)), 'w1_3_vs_w10_14': ((1, 3), (10, 14)), 'w1_5_vs_w10_14': ((1, 5), (10, 14)),
     'w1_4_vs_w9_14': ((1, 4), (9, 14)), 'w1_4_vs_w5_14': ((1, 4), (5, 14))}
by = {}
for s in S:
    assert s != 2025
    G = games(s); by[s] = {k: corr(G, *v) for k, v in W.items()} | {'late_odd_even_r': late_split(G)}
rank = lambda key, f: sorted(S, key=lambda s: f(by[s])).index(2026) + 1
res = {'by_season': by,
       'rank_2026_lowest': {k: rank(k, lambda d, k=k: d[k]['r']) for k in W} | {
           'spearman_w1_4_vs_w10_14': rank('', lambda d: d['w1_4_vs_w10_14']['spearman']),
           'late_odd_even_r': rank('', lambda d: d['late_odd_even_r'])}}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res['rank_2026_lowest'], indent=1))
for s in S: print(s, {k: (v['r'] if isinstance(v, dict) else v) for k, v in by[s].items()}, by[s]['w1_4_vs_w10_14']['spearman'], by[s]['w1_4_vs_w10_14']['late_games_per_team'])
