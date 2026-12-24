"""Independent review of C-20261223T1608Z-Q-025-S1 (desk B, 2026-12-24). Imports the finding's replay code without
its output step, then: (1) difficulty adjustment - Brier of same-season hindsight ratings (fit on the whole regular
season, all FBS-vs-FBS games) per period, and the replay's excess over it, early vs late, with the finding's
(season, week) block bootstrap; (2) week coverage; (3) input hashes. 2025 never loaded; regular season only.
Run from repo root: python3 -I research/autonomous/work/review-C-20261223T1608Z-Q-025-S1/review.py
"""
import hashlib, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('res = {')[0]; assert 'write_text' not in code
g = {'__file__': str(src), '__name__': 'finding'}; exec(compile(code, str(src), 'exec'), g)
preds, games, ridge, Phi, blocks = g['preds'], g['games'], g['ridge'], g['Phi'], g['blocks']
hind = {}
for s in g['SEASONS']:
    G = games(s); r, h = ridge(G, {}, 1.0)
    for x in G:
        hind[(s, x['week'], x['home'], x['away'])] = Phi((h * x['hfa'] + r[x['home']] - r[x['away']]) / 16)
# re-key preds to games: rebuild in same order to attach hindsight p
rows = []
for s in g['SEASONS']:
    G = games(s)
    for w in sorted({x['week'] for x in G}):
        if w > 14: continue
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            rows.append(hind[(s, w, x['home'], x['away'])])
assert len(rows) == len(preds)
for q, ph in zip(preds, rows): q['ph'] = ph
def stats(ps):
    br = np.mean([(q['p'] - q['y']) ** 2 for q in ps]); bh = np.mean([(q['ph'] - q['y']) ** 2 for q in ps]); return br, bh, br - bh
def analyse(ps):
    E = [q for q in ps if q['week'] <= 4]; L = [q for q in ps if 5 <= q['week'] <= 14]
    se, sl = stats(E), stats(L); be, bl = blocks(E), blocks(L); rng = np.random.default_rng(20261223); D = []
    for _ in range(2000):
        e = [q for i in rng.integers(0, len(be), len(be)) for q in be[i]]; l = [q for i in rng.integers(0, len(bl), len(bl)) for q in bl[i]]
        D.append(stats(e)[2] - stats(l)[2])
    r4 = lambda v: round(float(v), 4)
    return {'early': {'n': len(E), 'replay_brier': r4(se[0]), 'hindsight_brier': r4(se[1]), 'excess': r4(se[2])},
            'late': {'n': len(L), 'replay_brier': r4(sl[0]), 'hindsight_brier': r4(sl[1]), 'excess': r4(sl[2])},
            'excess_early_minus_late': r4(se[2] - sl[2]), 'ci95': [r4(np.percentile(D, 2.5)), r4(np.percentile(D, 97.5))]}
weeks = defaultdict(set)
for q in preds: weeks[q['season']].add(q['week'])
inputs = ['data/knowledge/acquired/games-2015.json'] + [f'research/v8/team-games/{s}.json.gz' for s in g['SEASONS']]
res = {'n_preds': len(preds), 'weeks_by_season': {s: [min(v), max(v)] for s, v in weeks.items()},
       'difficulty_adjusted_2016_2024': analyse([q for q in preds if q['season'] != 2026]),
       'difficulty_adjusted_2026': analyse([q for q in preds if q['season'] == 2026]),
       'input_sha256': {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in inputs}}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: v for k, v in res.items() if k != 'input_sha256'}, indent=1))
