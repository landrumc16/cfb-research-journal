"""C-20261222T1208Z-Q-003-S1: does the year-1 run-defense cost after a head-coach change recover in year 2?
Preregistered in preregistration.md (commit e556d6b8, before analysis). Uses C-20261214T1610Z-Q-003's defense_table and
blue-chip definition. Regular season 2018-2024 only (R-POST); 2025 never loaded (R-2025-W6-14). Run from the repo root:
    python3 -I research/autonomous/work/C-20261222T1208Z-Q-003-S1/recovery.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q3', ROOT / 'research/autonomous/work/C-20261214T1610Z-Q-003/run_defense.py')
q3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(q3)


def build():
    T = {s: q3.defense_table(s) for s in range(2018, 2025)}
    fnd = {(q3.canon(r['team']), r['season']): r for r in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']}
    def blue4(t, s):
        cls = [(fnd.get((t, y)) or {}).get('recruiting') or {} for y in range(s - 3, s + 1)]
        if any(c.get('blue_chip_share') is None or not c.get('players') for c in cls): return None
        return 100 * sum(c['blue_chip_share'] * c['players'] for c in cls) / sum(c['players'] for c in cls)
    co = lambda t, s: (fnd.get((t, s)) or {}).get('coaching') or {}
    rows = []
    for s in range(2019, 2024):
        for t in T[s]:
            if t not in T[s - 1] or t not in T[s + 1]: continue
            c0, c1, c2 = co(t, s - 1), co(t, s), co(t, s + 1)
            if not (c0.get('unambiguous_dominant_coach') and c1.get('unambiguous_dominant_coach') and c2.get('unambiguous_dominant_coach')): continue
            if c1.get('consecutive_observed_seasons') == 1 and c2.get('consecutive_observed_seasons') == 2: ten = 1
            elif c1.get('same_dominant_coach_as_prior_season') is True and c2.get('same_dominant_coach_as_prior_season') is True: ten = 0
            else: continue
            b_s, b_s1 = blue4(t, s), blue4(t, s + 1)
            vals = {}
            for m in ('def_rush_q', 'def_pass_q'):
                vals[m] = (T[s - 1][t].get(m), T[s][t].get(m), T[s + 1][t].get(m))
            if None in vals['def_rush_q'] or b_s is None or b_s1 is None: continue
            rows.append({'team': t, 's': s, 'tenure': ten, 'b_s': b_s, 'b_s1': b_s1, 'v': vals})
    return rows


def coef(rs, m, horizon, extra=False):
    y = np.array([r['v'][m][horizon] for r in rs]); q0 = np.array([r['v'][m][0] for r in rs])
    b = np.array([r['b_s'] if horizon == 1 else r['b_s1'] for r in rs]); ten = np.array([r['tenure'] for r in rs], float)
    cols = [np.ones(len(rs)), q0, b, ten]
    if extra:
        strong = (q0 >= np.percentile(q0, 200 / 3)).astype(float); cols += [strong, ten * strong]
    X = np.column_stack(cols); beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return beta[3] if not extra else (beta[3], beta[5])


def stats(rs, m='def_rush_q'):
    rs = [r for r in rs if None not in r['v'][m]]
    c1, c2 = coef(rs, m, 1), coef(rs, m, 2); main_, inter = coef(rs, m, 1, extra=True)
    return {'c1': c1, 'c2': c2, 'R': 1 - c2 / c1, 'interaction_strong_inherited': inter, 'tenure_not_strong': main_}


def boot(rs, m='def_rush_q', seed=20261222):
    teams = sorted({r['team'] for r in rs}); by = defaultdict(list)
    for r in rs: by[r['team']].append(r)
    rng = np.random.default_rng(seed); B = defaultdict(list)
    for _ in range(2000):
        b = [r for i in rng.integers(0, len(teams), len(teams)) for r in by[teams[i]]]
        for k, v in stats(b, m).items(): B[k].append(v)
    return {k: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)] for k, v in B.items()}, len(teams)


def main():
    rows = build(); pt = stats(rows); ci, nt = boot(rows)
    unstable = ci['c1'][0] <= 0 <= ci['c1'][1]
    verdict = 'inconclusive' if unstable else ('supported' if ci['R'][0] > 0.5 else 'contradicted' if ci['R'][1] < 0.5 else 'inconclusive')
    r3 = lambda d: {k: round(float(v), 3) for k, v in d.items()}
    no20 = [r for r in rows if not (r['s'] - 1 <= 2020 <= r['s'] + 1)]
    doc = {'question': 'C-20261214T1610Z-Q-003-S1', 'windows': len(rows), 'tenure_windows': sum(r['tenure'] for r in rows), 'teams': nt,
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'run_defense': r3(pt), 'ci95': ci, 'c1_ci_includes_zero': unstable, 'preregistered_verdict': verdict,
           'pass_defense_descriptive': r3(stats(rows, 'def_pass_q')),
           'without_2020_windows': {'windows': len(no20), **r3(stats(no20))}}
    (HERE / 'recovery.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
