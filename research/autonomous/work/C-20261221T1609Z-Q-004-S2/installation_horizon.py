"""C-20261214T0815Z-Q-004-S2: is the year-1/year-3 offensive-excess link stronger for new staffs than for continuing-
coach windows? Preregistered in preregistration.md (commit 86198821, pushed before analysis). Regular season 2016-2024
only via portability_study.season_table; 2025 never loaded (R-2025-W6-14); postseason excluded (R-POST).
Run from the repository root:
    python3 -I research/autonomous/work/C-20261221T1609Z-Q-004-S2/installation_horizon.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('ps', ROOT / 'research/v10/identity/portability_study.py')
ps = importlib.util.module_from_spec(spec); spec.loader.exec_module(ps)
_load = ps.load
ps.load = lambda season: [r for r in _load(season) if r.get('season_type') == 'regular' and season != 2025]
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
c = lambda t: ALIAS.get(t, t)
SEASONS = range(2016, 2025); MEAS = ['ppd_adj', 'pass_sr_adj', 'rush_sr_adj']


def main():
    T = {s: {c(t): v for t, v in ps.season_table(s)[0].items()} for s in SEASONS}
    coach = {}
    for r in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']:
        if r['season'] in SEASONS:
            k = r.get('coaching') or {}
            coach[(c(r['team']), r['season'])] = (k.get('unambiguous_dominant_coach'), k.get('consecutive_observed_seasons'), k.get('same_dominant_coach_as_prior_season'))
    rho = {m: {} for m in MEAS}
    for m in MEAS:
        for k in (1, 3):
            xs = [(T[s][t][m + '_pct'], T[s + k][t][m + '_pct']) for s in SEASONS if s + k in T for t in T[s] if t in T[s + k]
                  and T[s][t][m + '_pct'] is not None and T[s + k][t][m + '_pct'] is not None]
            a, b = np.array(xs, float).T; rho[m][k] = float(np.corrcoef(a, b)[0, 1])
    rows = []
    for s0 in range(2017, 2023):
        for t in T[s0]:
            if any(t not in T.get(s, {}) for s in (s0 - 1, s0, s0 + 2)): continue
            cs = [coach.get((t, s0 + i), (None, None, None)) for i in range(3)]
            if not all(x[0] for x in cs): continue
            if [x[1] for x in cs] == [1, 2, 3]: grp = 'tenure'
            elif all(x[2] is True for x in cs): grp = 'null'
            else: continue
            ex = {}
            for m in MEAS:
                p0, p1, p3 = T[s0 - 1][t][m + '_pct'], T[s0][t][m + '_pct'], T[s0 + 2][t][m + '_pct']
                if None in (p0, p1, p3): ex = None; break
                ex[m] = (p1 - (50 + rho[m][1] * (p0 - 50)), p3 - (50 + rho[m][3] * (p0 - 50)))
            if ex: rows.append({'team': t, 's0': s0, 'grp': grp, 'ex': ex})
    def r(rs, m):
        x = np.array([q['ex'][m] for q in rs]); return float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])
    def stat(rs, m):
        a = [q for q in rs if q['grp'] == 'tenure']; b = [q for q in rs if q['grp'] == 'null']
        return r(a, m), r(b, m)
    by = defaultdict(list)
    for q in rows: by[q['team']].append(q)
    teams = sorted(by); rng = np.random.default_rng(20261221); B = {m: [] for m in MEAS}
    for _ in range(2000):
        s = [q for i in rng.integers(0, len(teams), len(teams)) for q in by[teams[i]]]
        for m in MEAS:
            rt, rn = stat(s, m); B[m].append((rt - rn, rt, rn))
    out = {}
    for m in MEAS:
        rt, rn = stat(rows, m); A = np.array(B[m]); ci = lambda j: [round(float(np.percentile(A[:, j], q)), 3) for q in (2.5, 97.5)]
        sign = {g: {'year3_mean_when_year1_neg': round(float(np.mean([q['ex'][m][1] for q in rows if q['grp'] == g and q['ex'][m][0] < 0])), 1),
                    'year3_mean_when_year1_pos': round(float(np.mean([q['ex'][m][1] for q in rows if q['grp'] == g and q['ex'][m][0] >= 0])), 1)} for g in ('tenure', 'null')}
        out[m] = {'r_tenure': round(rt, 3), 'ci_tenure': ci(1), 'r_null': round(rn, 3), 'ci_null': ci(2), 'D': round(rt - rn, 3), 'ci_D': ci(0), 'by_year1_sign': sign}
    lo, hi = out['ppd_adj']['ci_D']
    verdict = 'supported' if lo > 0 else 'contradicted' if hi < 0.10 else 'inconclusive'
    doc = {'question': 'C-20261214T0815Z-Q-004-S2', 'n_tenure': sum(q['grp'] == 'tenure' for q in rows), 'n_null': sum(q['grp'] == 'null' for q in rows),
           'rho': {m: {k: round(v, 3) for k, v in d.items()} for m, d in rho.items()}, 'results': out, 'preregistered_verdict': verdict,
           'excluded': ['2025 (R-2025-W6-14)', 'postseason (R-POST)', 'adjusted-identity.json not loaded']}
    (HERE / 'installation_horizon.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
