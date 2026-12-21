"""C-20261221T2008Z-Q-022: does QB continuity change passing performance against strong pass defenses early vs late?
Preregistered in preregistration.md (commit 5f96d89f, before analysis). Regular season 2017-2024 only (R-POST);
2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261221T2008Z-Q-022/qb_early.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
canon = lambda t: ALIAS.get(t, t)
SEASONS = range(2017, 2025)


def season(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and ((r.get('off') or {}).get('rush') or 0) + ((r.get('off') or {}).get('db') or 0) >= 30 and (r['off'].get('db') or 0) >= 10]
    ret = {canon(t): v.get('percentPassingPPA') for t, v in json.load(open(ROOT / f'data/knowledge/acquired/returning-{s}.json'))['data'].items()}
    O = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]); L = [0.0, 0.0, 0.0, 0.0]  # off db_succ, db, sr succ, plays
    A = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])                         # allowed
    for r in rows:
        o = r['off']; t, op = canon(r['team']), canon(r['opp'])
        for acc in (O[t], A[op], L):
            acc[0] += o['db_succ']; acc[1] += o['db']; acc[2] += o['succ']; acc[3] += o['plays']
    out = []
    for r in rows:
        o = r['off']; t, op = canon(r['team']), canon(r['opp'])
        rp = ret.get(t)
        if rp is None: continue
        def loo(acc, i, j): return (acc[i] - o[['db_succ', 'db', 'succ', 'plays'][i]]) / (acc[j] - o[['db_succ', 'db', 'succ', 'plays'][j]])
        if O[t][1] - o['db'] <= 0 or A[op][1] - o['db'] <= 0: continue
        exp_db = loo(O[t], 0, 1) + loo(A[op], 0, 1) - loo(L, 0, 1)
        exp_sr = loo(O[t], 2, 3) + loo(A[op], 2, 3) - loo(L, 2, 3)
        out.append({'s': s, 'team': t, 'week': r['week'], 'cont': min(1.0, max(0.0, rp)), 'opp_allowed_db': loo(A[op], 0, 1),
                    'r_db': o['db_succ'] / o['db'] - exp_db, 'r_sr': o['succ'] / o['plays'] - exp_sr})
    c = np.array([x['cont'] for x in out]); d = np.array([x['opp_allowed_db'] for x in out])
    lo, hi = np.percentile(c, [100 / 3, 200 / 3]); dlo = np.percentile(d, 100 / 3)
    for x in out:
        x['grp'] = 'LOW' if x['cont'] <= lo else 'HIGH' if x['cont'] >= hi else 'MID'
        x['strong'] = x['opp_allowed_db'] <= dlo; x['early'] = x['week'] <= 5
    return out


def T(rows, key='r_db', strong=True):
    m = lambda g, e: np.mean([x[key] for x in rows if x['grp'] == g and x['strong'] == strong and x['early'] == e])
    return (m('LOW', True) - m('LOW', False)) - (m('HIGH', True) - m('HIGH', False))


def main():
    rows = [x for s in SEASONS for x in season(s)]
    by = defaultdict(list)
    for x in rows: by[(x['s'], x['team'])].append(x)
    keys = sorted(by); rng = np.random.default_rng(20261221); B = defaultdict(list)
    for _ in range(2000):
        b = [x for i in rng.integers(0, len(keys), len(keys)) for x in by[keys[i]]]
        B['T'].append(T(b)); B['placebo'].append(T(b, strong=False)); B['T_sr'].append(T(b, key='r_sr'))
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    t = T(rows); c = ci(B['T'])
    verdict = ('supported' if c[1] < 0 and t <= -0.02 else 'mixed' if c[1] < 0 else 'contradicted' if c[0] > -0.02 and c[1] < 0.02 else 'inconclusive')
    cells = {f'{g}_{"strong" if st else "other"}_{"early" if e else "late"}': {'n': sum(1 for x in rows if x['grp'] == g and x['strong'] == st and x['early'] == e),
             'mean_r_db': round(float(np.mean([x['r_db'] for x in rows if x['grp'] == g and x['strong'] == st and x['early'] == e])), 4)}
             for g in ('LOW', 'HIGH') for st in (True, False) for e in (True, False)}
    doc = {'question': 'Q-022', 'offense_games': len(rows), 'team_seasons': len(keys), 'seasons': list(SEASONS),
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)', '2026 (no returning file)'],
           'T_dropback_sr': round(t, 4), 'ci95': c, 'preregistered_verdict': verdict,
           'placebo_other_defenses': {'T': round(T(rows, strong=False), 4), 'ci95': ci(B['placebo'])},
           'T_overall_sr': {'T': round(T(rows, key='r_sr'), 4), 'ci95': ci(B['T_sr'])}, 'cells': cells}
    (HERE / 'qb_early.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
