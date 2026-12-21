"""C-20261221T0408Z-Q-002-S1: does returning passing production explain more of the year-1 offensive decline after a
head-coach change than total returning production? Preregistered in preregistration.md (commit 11c4988a, before
analysis). Outcome built without drive fields. Regular season only (R-POST); 2025 never loaded (R-2025-W6-14).
Run from the repository root:
    python3 -I research/autonomous/work/C-20261221T0408Z-Q-002-S1/qb_continuity.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
canon = lambda t: ALIAS.get(t, t)


def off_sr(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and ((r.get('off') or {}).get('rush') or 0) + ((r.get('off') or {}).get('db') or 0) >= 30 and r['off'].get('plays')]
    teams = sorted({canon(r['team']) for r in rows} | {canon(r['opp']) for r in rows}); ix = {t: i for i, t in enumerate(teams)}; T = len(teams)
    X = np.zeros((len(rows), 2 * T)); y = np.zeros(len(rows)); n = defaultdict(int)
    for k, r in enumerate(rows):
        X[k, ix[canon(r['team'])]] = 1; X[k, T + ix[canon(r['opp'])]] = 1; y[k] = r['off']['succ'] / r['off']['plays']; n[canon(r['team'])] += 1
    A = np.c_[np.ones(len(rows)), X]; reg = 1e-6 * np.eye(A.shape[1]); reg[0, 0] = 0
    b = np.linalg.solve(A.T @ A + reg, A.T @ y); o = b[1:T + 1] - b[1:T + 1].mean()
    eff = {t: o[ix[t]] for t in teams if n[t] >= 6}
    ks = sorted(eff, key=eff.get); return {t: 100 * i / (len(ks) - 1) for i, t in enumerate(ks)}


def build():
    Y = {s: off_sr(s) for s in range(2016, 2025)}
    F = json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']
    C = {(canon(r['team']), r['season']): r.get('coaching') or {} for r in F}
    rows = []
    for s in range(2017, 2025):
        ret = json.load(open(ROOT / f'data/knowledge/acquired/returning-{s}.json'))['data']
        ret = {canon(t): v for t, v in ret.items()}
        for t, y in Y[s].items():
            c, cp = C.get((t, s), {}), C.get((t, s - 1), {})
            v = ret.get(t) or {}
            if t not in Y[s - 1] or not (c.get('unambiguous_dominant_coach') and cp.get('unambiguous_dominant_coach')): continue
            if c.get('same_dominant_coach_as_prior_season') is None: continue
            if v.get('percentPPA') is None or v.get('percentPassingPPA') is None: continue
            rows.append({'team': t, 's': s, 'y': y, 'y0': Y[s - 1][t], 'change': 0.0 if c['same_dominant_coach_as_prior_season'] else 1.0,
                         'rt': 100 * v['percentPPA'], 'rp': 100 * v['percentPassingPPA']})
    return rows


def coef(rs, cols):
    X = np.c_[np.ones(len(rs)), np.column_stack([[r[c] for r in rs] for c in cols])]
    return dict(zip(cols, np.linalg.lstsq(X, np.array([r['y'] for r in rs]), rcond=None)[0][1:]))


def fit(rs):
    m0 = coef(rs, ['y0', 'change']); mt = coef(rs, ['y0', 'change', 'rt']); mp = coef(rs, ['y0', 'change', 'rp']); mb = coef(rs, ['y0', 'change', 'rt', 'rp'])
    c0, cT, cP = m0['change'], mt['change'], mp['change']
    return {'c0': c0, 'cT': cT, 'cP': cP, 'A_T': 1 - cT / c0, 'A_P': 1 - cP / c0, 'D': (1 - cP / c0) - (1 - cT / c0),
            'b_rt': mt['rt'], 'b_rp': mp['rp'], 'both_rt': mb['rt'], 'both_rp': mb['rp'], 'both_change': mb['change']}


def boot(rs, seed=20261221):
    teams = sorted({r['team'] for r in rs}); by = defaultdict(list)
    for r in rs: by[r['team']].append(r)
    rng = np.random.default_rng(seed); B = defaultdict(list)
    for _ in range(2000):
        b = [r for i in rng.integers(0, len(teams), len(teams)) for r in by[teams[i]]]
        for k, v in fit(b).items(): B[k].append(v)
    return {k: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)] for k, v in B.items()}, len(teams)


def main():
    rs = build(); pt = fit(rs); ci, nt = boot(rs)
    c0_ci = ci['c0']; d_ci = ci['D']
    unstable = c0_ci[0] <= 0 <= c0_ci[1]
    verdict = 'inconclusive' if unstable else ('supported' if d_ci[0] > 0 else 'contradicted' if d_ci[1] < 0 else 'inconclusive')
    r3 = lambda d: {k: round(float(v), 3) for k, v in d.items()}
    sub = [r for r in rs if r['s'] not in (2020, 2021)]
    doc = {'question': 'C-20261214T0414Z-Q-002-S1', 'rows': len(rs), 'changes': int(sum(r['change'] for r in rs)), 'teams': nt,
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'], 'outcome': 'opponent-adjusted offensive success-rate percentile (no drive fields)',
           'primary': r3(pt), 'ci95': ci, 'c0_ci_includes_zero': unstable, 'preregistered_verdict': verdict,
           'mean_returning': {'change': {'rt': round(float(np.mean([r['rt'] for r in rs if r['change']])), 1), 'rp': round(float(np.mean([r['rp'] for r in rs if r['change']])), 1)},
                              'continuity': {'rt': round(float(np.mean([r['rt'] for r in rs if not r['change']])), 1), 'rp': round(float(np.mean([r['rp'] for r in rs if not r['change']])), 1)}},
           'without_2020_2021_targets': {'rows': len(sub), **r3(fit(sub))}}
    (HERE / 'qb_continuity.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
