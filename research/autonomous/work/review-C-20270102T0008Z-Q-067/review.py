"""Desk B contrary checks for C-20270102T0008Z-Q-067 (per-conference weeks 5-8 Brier). Reuses conf_brier.py code up to
its output step (the output write is asserted absent). 2025 never loaded. Conference level only.
Run from the repository root: python3 -I research/autonomous/work/review-C-20270102T0008Z-Q-067/review.py
"""
import json
from math import comb
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20270102T0008Z-Q-067/conf_brier.py'
code = src.read_text().split('\nconfs26 = ')[0]; assert "conf_brier.json" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
E, S, REF = g['E'], g['S'], g['REF']
def judge(target, pool):  # same rule as the finding, applied to any target season against the other pool seasons
    cs = sorted(c for (s, c) in E if s == target and 'indep' not in c.lower())
    above, exc = 0, {}
    n_el = 0
    for c in cs:
        ref = [float(np.mean(E[(s, c)])) for s in pool if s != target and len(E.get((s, c), [])) >= 10]
        if len(ref) < 3: continue
        n_el += 1; med = float(np.median(ref)); b = float(np.mean(E[(target, c)]))
        above += b > med; exc[c] = len(E[(target, c)]) * (b - med)
    pos = {c: v for c, v in exc.items() if v > 0}; tot = sum(pos.values()); top = max(pos.values()) / tot if tot else 0.0
    half = above >= n_el / 2
    return {'eligible': n_el, 'above_median': int(above), 'max_share': round(top, 4),
            'verdict': 'supported' if half and top <= 0.40 else 'contradicted' if (not half) or top > 0.60 else 'inconclusive'}
placebo = {s: judge(s, REF) for s in REF}
same_conf = {s: round(float(np.mean([e for (t, c), v in E.items() if t == s and 'indep' not in c.lower() for e in v])), 4) for s in S}
no_sec_2026 = round(float(np.mean([e for (t, c), v in E.items() if t == 2026 and c != 'SEC' and 'indep' not in c.lower() for e in v])), 4)
res = {'placebo_reference_seasons': placebo,
       'placebo_supported_count': sum(v['verdict'] == 'supported' for v in placebo.values()),
       'binomial_p_6plus_of_10_at_half': round(sum(comb(10, k) for k in range(6, 11)) / 2 ** 10, 4),
       'same_conf_brier_by_season': same_conf, 'same_conf_2026_without_SEC': no_sec_2026,
       'rank_2026_worst_all': sorted(S, key=lambda s: -same_conf[s]).index(2026) + 1,
       'rank_2026_without_SEC_worst': sorted([s for s in S if s != 2026] + ['x'], key=lambda s: -(no_sec_2026 if s == 'x' else same_conf[s])).index('x') + 1,
       'judge_2026_without_Pac12': None}
# Pac-12 membership changed wholesale; rerun the 2026 rule without it
E2 = {k: v for k, v in E.items() if not (k[0] == 2026 and k[1] == 'Pac-12')}; g['E'] = E2; E_bak = E; E = E2
res['judge_2026_without_Pac12'] = judge(2026, REF); E = E_bak
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
