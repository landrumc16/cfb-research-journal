"""Independent review checks for C-20261226T1212Z-Q-038 (not part of the finding).
1. The per-7-day coefficient and the bye-vs-normal mean residual by season, and pooled without 2020 (irregular
   schedules, cancellations that create long gaps).
2. Restricting bye cases to 13-15 days of rest (an ordinary one-week bye), excluding longer gaps.
Reuses rest.py's rows, rest values and calibration (not its output). Season-block bootstrap for the pooled
without-2020 estimates, 2,000 reps, seed 20261227.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261226T1212Z-Q-038/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261226T1212Z-Q-038/rest.py'
code = src.read_text().split('\nbase, idx = analyse(rows)')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
rows, calib, cat = g['rows'], g['calib'], g['cat']
def stats(rs, keep, bye_max=99):
    e = calib(rs); idx = [i for i, r in enumerate(rs) if 4 <= r['w'] <= 14 and r['rh'] is not None and r['ra'] is not None and keep(r)]
    Rv = np.array([max(-14, min(14, rs[i]['rh'] - rs[i]['ra'])) for i in idx], float); E = np.array([e[i] for i in idx])
    b = np.linalg.lstsq(np.c_[np.ones(len(Rv)), Rv], E, rcond=None)[0][1] * 7 if len(idx) > 10 else None
    bye = []
    for i in idx:
        rh, ra = rs[i]['rh'], rs[i]['ra']; ch, ca = cat(rh), cat(ra)
        if {ch, ca} == {'bye', 'normal'} and max(rh, ra) <= bye_max: bye.append(e[i] if ch == 'bye' else -e[i])
    return (None if b is None else float(b)), (float(np.mean(bye)) if bye else None), len(bye), len(idx)
by_season = {}
for s in range(2017, 2025):
    c, m, nb, n = stats(rows, lambda r, s=s: r['s'] == s); by_season[s] = {'games': n, 'coef_per_7': None if c is None else round(c, 2), 'bye_n': nb, 'bye_mean': None if m is None else round(m, 2)}
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
def pooled(keep, bye_max=99, seed=20261227):
    c, m, nb, n = stats(rows, keep, bye_max); ss = sorted(s for s in by if any(keep(r) for r in by[s])); rng = np.random.default_rng(seed); C, M = [], []
    for _ in range(2000):
        rs = [r for k in rng.integers(0, len(ss), len(ss)) for r in by[ss[k]]]; a, b, _, _ = stats(rs, keep, bye_max)
        if a is not None: C.append(a)
        if b is not None: M.append(b)
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]
    return {'games': n, 'coef_per_7': round(c, 3), 'ci95_coef': ci(C), 'bye_n': nb, 'bye_mean': round(m, 3), 'ci95_bye': ci(M)}
out = {'by_season': by_season, 'pooled_without_2020': pooled(lambda r: r['s'] != 2020),
       'bye_13_15_days_only_all_seasons': pooled(lambda r: True, bye_max=15)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
