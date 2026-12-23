"""C-20261223T0808Z-Q-002-S2: is the year-1 offensive decline larger after a prior season with an in-season change or
interim coach (2+ head coaches listed) than after an off-season departure (1 listed)? Preregistered in
preregistration.md (same folder). Reuses Q-002's sample code. Regular season only; 2025 never loaded.
Run from the repository root: python3 -I research/autonomous/work/C-20261223T0808Z-Q-002-S2/interim.py
"""
import gzip, importlib.util, json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q2', ROOT / 'research/autonomous/work/C-20261214T0414Z-Q-002/decline.py')
q2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(q2); ps, canon = q2.ps, q2.canon
fnd = {(canon(r['team']), r['season']): (r.get('coaching') or {}) for r in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']}
tables = {s: {canon(t): v for t, v in ps.season_table(s)[0].items()} for s in range(2016, 2025)}
ret = {}
for s in q2.TARGETS:
    for t, v in json.load(open(ROOT / f'data/knowledge/acquired/returning-{s}.json'))['data'].items():
        if v.get('percentPPA') is not None: ret[(canon(t), s)] = 100 * v['percentPPA']
rows, drops = [], Counter()
for s in q2.TARGETS:
    for t, cur in tables[s].items():
        c = fnd.get((t, s)) or {}
        if not c.get('unambiguous_dominant_coach'): drops['ambiguous_or_unknown'] += 1; continue
        change = c.get('consecutive_observed_seasons') == 1
        if not change and not c.get('same_dominant_coach_as_prior_season'): drops['ambiguous_or_unknown'] += 1; continue
        prior = tables[s - 1].get(t)
        if not prior or prior.get('ppd_adj_pct') is None or cur.get('ppd_adj_pct') is None: drops['no_prior_stats'] += 1; continue
        if (t, s) not in ret: drops['no_returning'] += 1; continue
        p = fnd.get((t, s - 1)) or {}; n = p.get('reported_assignments')
        if change and n is None: drops['change_prior_assignments_missing'] += 1; continue
        ins = int(change and n >= 2); late = int(ins and bool(p.get('unambiguous_dominant_coach')))
        rows.append({'team': t, 'season': s, 'change': int(change), 'INS': ins, 'OFF': int(change and n == 1),
                     'INS_late': late, 'INS_mid': ins - late, 'ret': ret[(t, s)], 'ppd': cur['ppd_adj_pct'], 'ppd_prev': prior['ppd_adj_pct'],
                     'pass': cur.get('pass_sr_adj_pct'), 'pass_prev': prior.get('pass_sr_adj_pct')})
def fit(rs, y='ppd', prev='ppd_prev', groups=('INS', 'OFF'), extra=()):
    rs = [r for r in rs if r[y] is not None and r[prev] is not None]
    X = np.array([[1, r[prev]] + [r[e] for e in extra] + [r[g] for g in groups] for r in rs], float)
    b = np.linalg.lstsq(X, np.array([r[y] for r in rs], float), rcond=None)[0]
    return dict(zip(groups, b[-len(groups):]))
by = defaultdict(list)
for r in rows: by[r['team']].append(r)
teams = sorted(by)
def boot(rs, stat, **kw):
    sub = defaultdict(list)
    for r in rs: sub[r['team']].append(r)
    tm = sorted(sub); rng = np.random.default_rng(20261223); B = []
    for _ in range(2000):
        B.append(stat(fit([r for i in rng.integers(0, len(tm), len(tm)) for r in sub[tm[i]]], **kw)))
    return [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)]
def block(rs, **kw):
    f = fit(rs, **kw); g = kw.get('groups', ('INS', 'OFF'))
    out = {k: {'coef': round(float(v), 2), 'ci95': boot(rs, lambda d, k=k: d[k], **kw)} for k, v in f.items()}
    if 'INS' in g and 'OFF' in g:
        out['D_INS_minus_OFF'] = {'coef': round(float(f['INS'] - f['OFF']), 2), 'ci95': boot(rs, lambda d: d['INS'] - d['OFF'], **kw)}
    return out
prim = block(rows); lo, hi = prim['D_INS_minus_OFF']['ci95']
verdict = 'supported' if hi < 0 else 'contradicted' if lo > 0 else 'inconclusive'
no2021 = [r for r in rows if r['season'] not in (2020, 2021)]
out = {'n_rows': len(rows), 'n_teams': len(teams), 'n_INS': sum(r['INS'] for r in rows), 'n_INS_late': sum(r['INS_late'] for r in rows),
       'n_INS_mid': sum(r['INS_mid'] for r in rows), 'n_OFF': sum(r['OFF'] for r in rows), 'n_continuity': sum(1 - r['change'] for r in rows),
       'drops': dict(drops),
       'mean_prior_ppd_pct': {g: round(float(np.mean([r['ppd_prev'] for r in rows if r[g]])), 1) for g in ('INS', 'OFF')} | {'continuity': round(float(np.mean([r['ppd_prev'] for r in rows if not r['change']])), 1)},
       'primary': prim, 'preregistered_verdict': verdict,
       'secondary': {'a_INS_split_late_vs_mid': block(rows, groups=('INS_late', 'INS_mid', 'OFF')),
                     'b_with_returning_production': block(rows, extra=('ret',)),
                     'c_targets_without_2020_2021': block(no2021) | {'n_INS': sum(r['INS'] for r in no2021), 'n_OFF': sum(r['OFF'] for r in no2021)},
                     'd_pass_success_outcome': block(rows, y='pass', prev='pass_prev')}}
(HERE / 'interim.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
