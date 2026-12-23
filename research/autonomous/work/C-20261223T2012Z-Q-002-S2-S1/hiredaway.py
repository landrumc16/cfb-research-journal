"""C-20261223T2012Z-Q-002-S2-S1: among off-season head-coach changes, is the year-1 offensive decline larger when the
prior offense was top third (proxy for a successful coach hired away)? Preregistered in preregistration.md. Rebuilds
rows from C-20261223T0808Z-Q-002-S2/interim.py without rewriting its output. Regular season only; 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20261223T2012Z-Q-002-S2-S1/hiredaway.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T0808Z-Q-002-S2/interim.py'
txt = src.read_text()
code = txt.split('prim = block(rows)')[0]  # sample construction and helpers only; no bootstraps, no writes
assert 'write_text' not in code
g = {'__file__': str(src), '__name__': 'origin'}; exec(compile(code, str(src), 'exec'), g)
rows = [dict(r) for r in g['rows']]; TOP = 200 / 3
for r in rows:
    top = int(r['ppd_prev'] >= TOP)
    r['OFF_top'] = r['OFF'] * top; r['OFF_rest'] = r['OFF'] * (1 - top)
    r['CONT_top'] = (1 - r['change']) * top; r['prev_sq'] = (r['ppd_prev'] - 50) ** 2 / 100
    r['pass_prev_sq'] = None if r['pass_prev'] is None else (r['pass_prev'] - 50) ** 2 / 100
def fit(rs, y='ppd', prev='ppd_prev', groups=('INS', 'OFF_top', 'OFF_rest'), extra=()):
    rs = [r for r in rs if r[y] is not None and r[prev] is not None and all(r[e] is not None for e in extra)]
    X = np.array([[1, r[prev]] + [r[e] for e in extra] + [r[k] for k in groups] for r in rs], float)
    b = np.linalg.lstsq(X, np.array([r[y] for r in rs], float), rcond=None)[0]
    return dict(zip(groups, b[-len(groups):]))
def boot(rs, stat, **kw):
    sub = defaultdict(list)
    for r in rs: sub[r['team']].append(r)
    tm = sorted(sub); rng = np.random.default_rng(20261223); B = []
    for _ in range(2000):
        B.append(stat(fit([r for i in rng.integers(0, len(tm), len(tm)) for r in sub[tm[i]]], **kw)))
    return [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)]
def block(rs, **kw):
    f = fit(rs, **kw)
    out = {k: {'coef': round(float(v), 2), 'ci95': boot(rs, lambda d, k=k: d[k], **kw)} for k, v in f.items()}
    out['D_top_minus_rest'] = {'coef': round(float(f['OFF_top'] - f['OFF_rest']), 2), 'ci95': boot(rs, lambda d: d['OFF_top'] - d['OFF_rest'], **kw)}
    return out
prim = block(rows); lo, hi = prim['D_top_minus_rest']['ci95']
verdict = 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive'
no2021 = [r for r in rows if r['season'] not in (2020, 2021)]
G4 = ('INS', 'OFF_top', 'OFF_rest', 'CONT_top')
out = {'n_rows': len(rows), 'n_OFF_top': sum(r['OFF_top'] for r in rows), 'n_OFF_rest': sum(r['OFF_rest'] for r in rows),
       'n_CONT_top': sum(r['CONT_top'] for r in rows), 'n_INS': sum(r['INS'] for r in rows),
       'mean_prior_ppd_pct': {k: round(float(np.mean([r['ppd_prev'] for r in rows if r[k]])), 1) for k in ('OFF_top', 'OFF_rest', 'CONT_top')},
       'raw_mean_change_ppd_pct': {k: round(float(np.mean([r['ppd'] - r['ppd_prev'] for r in rows if r[k]])), 1) for k in ('OFF_top', 'OFF_rest', 'CONT_top')},
       'primary': prim, 'preregistered_verdict': verdict,
       'secondary': {'a1_quadratic_prior': block(rows, extra=('prev_sq',)),
                     'a2_top_continuity_indicator': block(rows, groups=G4) | {'OFF_top_minus_CONT_top': {
                         'coef': round(float((lambda f: f['OFF_top'] - f['CONT_top'])(fit(rows, groups=G4))), 2),
                         'ci95': boot(rows, lambda d: d['OFF_top'] - d['CONT_top'], groups=G4)}},
                     'b_with_returning_production': block(rows, extra=('ret',)),
                     'c_targets_without_2020_2021': block(no2021) | {'n_OFF_top': sum(r['OFF_top'] for r in no2021), 'n_OFF_rest': sum(r['OFF_rest'] for r in no2021)},
                     'd_pass_success_outcome': block(rows, y='pass', prev='pass_prev')}}
(HERE / 'hiredaway.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
