"""C-20270102T1207Z-Q-071: concentration of early-to-late rating changes (weeks 1-4 vs weeks 10-14), FBS-vs-FBS regular
seasons 2016-2024 and 2026. Preregistered in preregistration.md. Reuses the fitting code of
C-20270101T1608Z-Q-065/early_info.py (code up to its output step). 2025 never loaded. No team names written.
Run from the repository root: python3 -I research/autonomous/work/C-20270102T1207Z-Q-071/movers.py
"""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20270101T1608Z-Q-065/early_info.py'
code = src.read_text().split('\nout = {}')[0]; assert "early_info.json" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
season, S = g['season'], g['S']
def z(v): return (v - v.mean()) / v.std(ddof=1)
def t10(d):
    q = np.sort(d ** 2)[::-1]; k = math.ceil(0.1 * len(d)); return float(q[:k].sum() / q.sum())
def kurt(d):
    c = d - d.mean(); return float(np.mean(c ** 4) / np.mean(c ** 2) ** 2 - 3)
by, D = {}, {}
for s in S:
    assert s != 2025
    _, (b, y) = season(s, 1.0); d = z(y) - z(b); D[s] = d
    by[s] = {'teams': len(d), 'T10': round(t10(d), 4), 'excess_kurtosis': round(kurt(d), 4), 'mean_d2': round(float(np.mean(d ** 2)), 4),
             'n_abs_gt1': int((abs(d) > 1).sum()), 'n_abs_gt2': int((abs(d) > 2).sum()), 'r': round(float(np.corrcoef(b, y)[0, 1]), 4)}
rng = np.random.default_rng(20270102); d26 = D[2026]
B = [t10(d26[rng.integers(0, len(d26), len(d26))]) for _ in range(2000)]
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
ref = [by[s]['T10'] for s in S[:-1]]; ref_no20 = [by[s]['T10'] for s in S[:-1] if s != 2020]; v = by[2026]['T10']
out = {'by_season': by, 'T10_2026': v, 'T10_ci95_2026': ci, 'T10_range_2016_2024': [min(ref), max(ref)],
       'T10_median_2016_2024': round(float(np.median(ref)), 4), 'T10_range_excl_2020': [min(ref_no20), max(ref_no20)],
       'rank_2026_T10_of_10_high_to_low': sorted(S, key=lambda s: -by[s]['T10']).index(2026) + 1,
       'rank_2026_kurtosis_of_10_high_to_low': sorted(S, key=lambda s: -by[s]['excess_kurtosis']).index(2026) + 1,
       'rank_2026_n_abs_gt1_of_10_high_to_low': sorted(S, key=lambda s: -by[s]['n_abs_gt1'] / by[s]['teams']).index(2026) + 1,
       'preregistered_verdict': 'supported' if v > max(ref) else 'contradicted' if v <= float(np.median(ref)) else 'inconclusive'}
(HERE / 'movers.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, by[s])
