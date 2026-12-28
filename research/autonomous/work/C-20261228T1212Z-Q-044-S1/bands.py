"""C-20261228T1212Z-Q-044-S1: no-prior replay Brier by predicted-margin band and a band-standardised Brier per season,
weeks 5-14, 2016-2024 and 2026. Preregistered in preregistration.md. Imports C-20261228T0412Z-Q-044/predictability.py's
code up to its season loop (not its output). 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/C-20261228T1212Z-Q-044-S1/bands.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\ndef run(s, with_prior):')[0]; assert "(HERE / 'predictability.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi, S = g['games'], g['ridge'], g['Phi'], g['S']
def run(s):
    G = games(s); P = []
    for w in sorted({x['week'] for x in G}):
        if not (5 <= w <= 14): continue
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            P.append({'w': w, 'm': m, 'b': (q := (Phi(m / 16) - int(x['margin'] > 0)) ** 2)})
    return P
band = lambda m: 0 if abs(m) < 7 else 1 if abs(m) < 14 else 2
D = {s: run(s) for s in S}
allg = [q for s in S for q in D[s]]; W = np.array([np.mean([band(q['m']) == k for q in allg]) for k in range(3)])
def std(P):
    bb = [[q['b'] for q in P if band(q['m']) == k] for k in range(3)]
    return float(sum(W[k] * np.mean(bb[k]) for k in range(3))) if all(bb) else None
by = {s: {'standardised_brier': round(std(D[s]), 4), 'bands': {k: {'n': sum(band(q['m']) == k for q in D[s]), 'brier': round(float(np.mean([q['b'] for q in D[s] if band(q['m']) == k])), 4)} for k in range(3)}} for s in S}
bl = defaultdict(list)
for q in D[2026]: bl[q['w']].append(q)
bl = list(bl.values()); rng = np.random.default_rng(20261228); B = []
for _ in range(2000):
    v = std([q for k in rng.integers(0, len(bl), len(bl)) for q in bl[k]])
    if v is not None: B.append(v)
ci = [round(float(np.percentile(B, 2.5)), 4), round(float(np.percentile(B, 97.5)), 4)]
ref = [by[s]['standardised_brier'] for s in S[:-1]]; lo, hi = min(ref), max(ref); v = by[2026]['standardised_brier']
rank = {k: 1 + sum(by[s]['bands'][k]['brier'] > by[2026]['bands'][k]['brier'] for s in S[:-1]) for k in range(3)}
out = {'band_weights_pooled': [round(float(x), 3) for x in W], 'by_season': by, 'standardised_2026': v, 'ci95_2026': ci, 'range_2016_2024': [lo, hi],
       'rank_2026_within_band_worst_is_1': rank,
       'preregistered_verdict': 'supported' if ci[0] > hi else 'contradicted' if lo <= v <= hi else 'inconclusive'}
(HERE / 'bands.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
