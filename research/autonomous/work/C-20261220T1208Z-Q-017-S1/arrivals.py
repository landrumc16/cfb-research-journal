"""C-20261220T1208Z-Q-017-S1: is movement toward talent driven by the arriving class or the returning roster?
Preregistered in preregistration.md (commit 34734493, before analysis). Reuses C-20261216T1208Z-Q-017's builders
(2019-2024 seasons; 2025 never loaded, R-2025-W6-14; regular season only). Run from the repository root:
    python3 -I research/autonomous/work/C-20261220T1208Z-Q-017-S1/arrivals.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261216T1208Z-Q-017/talent_gap.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def build():
    tal, coach = m.talent(); E, TP = {}, {}
    for s in m.SEASONS:
        eff = m.efficiency(s); common = [t for t in eff if (t, s) in tal]
        ep = m.pct({t: eff[t] for t in common}); tp = m.pct({t: tal[(t, s)] for t in common})
        for t in common: E[(t, s)] = ep[t]; TP[(t, s)] = tp[t]
    F = json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']
    ret = {(m.canon(r['team']), r['season']): (r.get('roster') or {}).get('retained_share_of_prior_roster') for r in F}
    rows = []
    for (t, s) in E:
        if (t, s + 1) in E and isinstance(ret.get((t, s + 1)), (int, float)):
            rows.append({'team': t, 's': s, 'eff': E[(t, s)], 'eff1': E[(t, s + 1)], 'tal': TP[(t, s)],
                         'd_tal': TP[(t, s + 1)] - TP[(t, s)], 'ret': 100 * ret[(t, s + 1)], 'same_coach': coach.get((t, s + 1))})
    return rows


def ols(rs, cols):
    X = np.c_[np.ones(len(rs)), np.column_stack([[r[c] for r in rs] for c in cols])]
    return dict(zip(cols, np.linalg.lstsq(X, np.array([r['eff1'] for r in rs]), rcond=None)[0][1:]))


def fit(rs):
    b0 = ols(rs, ['eff', 'tal']); b1 = ols(rs, ['eff', 'tal', 'd_tal', 'ret'])
    return {'c0': b0['tal'], 'c1': b1['tal'], 'A': 1 - b1['tal'] / b0['tal'], 'd_tal': b1['d_tal'], 'ret': b1['ret'], 'eff1_coef': b1['eff']}


def boot(rs, reps=2000, seed=20261220):
    teams = sorted({r['team'] for r in rs}); by = defaultdict(list)
    for r in rs: by[r['team']].append(r)
    rng = np.random.default_rng(seed); B = defaultdict(list)
    for _ in range(reps):
        b = [r for i in rng.integers(0, len(teams), len(teams)) for r in by[teams[i]]]
        for k, v in fit(b).items(): B[k].append(v)
    return {k: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)] for k, v in B.items()}, len(teams)


def main():
    rows = build(); pt = fit(rows); ci, nt = boot(rows)
    verdict = ('supported' if ci['d_tal'][0] > 0 and ci['A'][0] > 0.5 else 'contradicted' if ci['A'][1] < 0.5 else 'inconclusive')
    r4 = lambda d: {k: round(float(v), 4) for k, v in d.items()}
    sub = lambda rs: {'n': len(rs), **r4(fit(rs))}
    doc = {'question': 'C-20261216T1208Z-Q-017-S1', 'pairs': len(rows), 'teams': nt, 'pair_seasons': sorted({r['s'] for r in rows}),
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'primary': r4(pt), 'ci95': ci, 'preregistered_verdict': verdict,
           'sd_d_tal': round(float(np.std([r['d_tal'] for r in rows])), 2), 'sd_ret_pp': round(float(np.std([r['ret'] for r in rows])), 2),
           'without_2020_pairs': sub([r for r in rows if r['s'] not in (2019, 2020)]),
           'same_coach': sub([r for r in rows if r['same_coach'] is True]), 'changed_coach': sub([r for r in rows if r['same_coach'] is False])}
    (HERE / 'arrivals.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
