"""C-20270102T2007Z-Q-073: early-to-late rating change (weeks 1-4 vs weeks 10-14) by third of the weeks 1-4 rating,
FBS-vs-FBS regular seasons 2016-2024 and 2026. Preregistered in preregistration.md. Reuses the fitting code of
C-20270101T1608Z-Q-065/early_info.py (code up to its output step). 2025 never loaded. No team names written.
Run from the repository root: python3 -I research/autonomous/work/C-20270102T2007Z-Q-073/tiers.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20270101T1608Z-Q-065/early_info.py'
code = src.read_text().split('\nout = {}')[0]; assert "early_info.json" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
season, S = g['season'], g['S']
TIERS = ('top', 'middle', 'bottom')
def z(v): return (v - v.mean()) / v.std(ddof=1)
def split(ze, d):
    n = len(ze); k = n // 3; o = np.argsort(-ze, kind='stable')
    return {'top': d[o[:k]], 'middle': d[o[k:n - k]], 'bottom': d[o[n - k:]]}
def conc(ze, d):
    t = split(ze, d); ss = {k: float((v ** 2).sum()) for k, v in t.items()}; tot = sum(ss.values())
    top = max(ss, key=ss.get); return ss[top] / tot, top, t, ss, tot
by, Z = {}, {}
for s in S:
    assert s != 2025
    _, (b, y) = season(s, 1.0); ze = z(b); d = z(y) - ze; Z[s] = (ze, d)
    C, top, t, ss, tot = conc(ze, d)
    by[s] = {'teams': len(d), 'C': round(C, 4), 'largest_tier': top,
             'share_d2': {k: round(ss[k] / tot, 4) for k in TIERS}, 'n': {k: len(t[k]) for k in TIERS},
             'mean_abs_d': {k: round(float(np.abs(t[k]).mean()), 4) for k in TIERS},
             'mean_d': {k: round(float(t[k].mean()), 4) for k in TIERS}}
ze26, d26 = Z[2026]; rng = np.random.default_rng(20270102); B = []
for _ in range(2000):
    i = rng.integers(0, len(d26), len(d26)); B.append(conc(ze26[i], d26[i])[0])
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
ref = [by[s]['C'] for s in S[:-1]]; v = by[2026]['C']
ranks = {k: sorted(S, key=lambda s: -by[s]['mean_abs_d'][k]).index(2026) + 1 for k in TIERS}
out = {'by_season': by, 'C_2026': v, 'C_ci95_2026': ci, 'largest_tier_2026': by[2026]['largest_tier'],
       'C_range_2016_2024': [min(ref), max(ref)], 'C_median_2016_2024': round(float(np.median(ref)), 4),
       'rank_2026_mean_abs_d_high_to_low': ranks,
       'mean_abs_d_range_2016_2024': {k: [min(by[s]['mean_abs_d'][k] for s in S[:-1]), max(by[s]['mean_abs_d'][k] for s in S[:-1])] for k in TIERS},
       'preregistered_verdict': 'supported' if v > max(ref) else 'contradicted' if v <= float(np.median(ref)) else 'inconclusive'}
(HERE / 'tiers.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, by[s]['C'], by[s]['largest_tier'], by[s]['share_d2'], by[s]['mean_abs_d'], by[s]['mean_d'])
