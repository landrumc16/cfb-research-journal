"""Independent review of C-20261221T1609Z-Q-004-S2 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261221T1609Z-Q-004-S2/matched_null.py
Rebuilds the finding's tenure and continuing-coach windows with its own definitions (season_table regular season 2016-2024,
foundation coaching flags, all-program lag correlations), keeping the continuing coach's tenure year at s0. Compares the
tenure-window correlation of year-1 and year-3 ppd excess with (a) continuing windows whose coach was in tenure year 2
at s0 (recently hired, survived; the closest match on selection), (b) tenure year >= 4 at s0, and (c) all windows
excluding any window that includes 2020. Team-clustered bootstrap 2,000, seed 20261222.
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('ps', ROOT / 'research/v10/identity/portability_study.py')
ps = importlib.util.module_from_spec(spec); spec.loader.exec_module(ps)
_load = ps.load; ps.load = lambda season: [r for r in _load(season) if r.get('season_type') == 'regular' and season != 2025]
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
c = lambda t: ALIAS.get(t, t); SEASONS = range(2016, 2025); m = 'ppd_adj'
T = {s: {c(t): v for t, v in ps.season_table(s)[0].items()} for s in SEASONS}
coach = {}
for r in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']:
    if r['season'] in SEASONS:
        k = r.get('coaching') or {}
        coach[(c(r['team']), r['season'])] = (k.get('unambiguous_dominant_coach'), k.get('consecutive_observed_seasons'), k.get('same_dominant_coach_as_prior_season'))
rho = {}
for k in (1, 3):
    xs = [(T[s][t][m + '_pct'], T[s + k][t][m + '_pct']) for s in SEASONS if s + k in T for t in T[s] if t in T[s + k] and T[s][t][m + '_pct'] is not None and T[s + k][t][m + '_pct'] is not None]
    a, b = np.array(xs, float).T; rho[k] = float(np.corrcoef(a, b)[0, 1])
rows = []
for s0 in range(2017, 2023):
    for t in T[s0]:
        if any(t not in T.get(s, {}) for s in (s0 - 1, s0, s0 + 2)): continue
        cs = [coach.get((t, s0 + i), (None, None, None)) for i in range(3)]
        if not all(x[0] for x in cs): continue
        if [x[1] for x in cs] == [1, 2, 3]: grp = 'tenure'
        elif all(x[2] is True for x in cs): grp = 'null'
        else: continue
        p0, p1, p3 = T[s0 - 1][t][m + '_pct'], T[s0][t][m + '_pct'], T[s0 + 2][t][m + '_pct']
        if None in (p0, p1, p3): continue
        rows.append({'team': t, 's0': s0, 'grp': grp, 'ty': cs[0][1], 'e1': p1 - (50 + rho[1] * (p0 - 50)), 'e3': p3 - (50 + rho[3] * (p0 - 50))})
def r(rs): x = np.array([[q['e1'], q['e3']] for q in rs]); return float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])
def compare(null_sel, all_sel=lambda q: True):
    rs = [q for q in rows if all_sel(q) and (q['grp'] == 'tenure' or null_sel(q))]
    by = defaultdict(list)
    for q in rs: by[q['team']].append(q)
    teams = sorted(by); rng = np.random.default_rng(20261222); B = []
    for _ in range(2000):
        s = [q for i in rng.integers(0, len(teams), len(teams)) for q in by[teams[i]]]
        a = [q for q in s if q['grp'] == 'tenure']; b = [q for q in s if q['grp'] == 'null']
        if len(a) > 5 and len(b) > 5: B.append(r(a) - r(b))
    a = [q for q in rs if q['grp'] == 'tenure']; b = [q for q in rs if q['grp'] == 'null']
    return {'n_tenure': len(a), 'n_null': len(b), 'r_tenure': round(r(a), 3), 'r_null': round(r(b), 3), 'D': round(r(a) - r(b), 3),
            'ci_D': [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]}
out = {'note': 'review checks (exploratory; no verdict weight)', 'rows': len(rows),
       'replication_all_null': compare(lambda q: q['grp'] == 'null'),
       'a_null_tenure_year_2_at_s0': compare(lambda q: q['grp'] == 'null' and q['ty'] == 2),
       'b_null_tenure_year_4plus_at_s0': compare(lambda q: q['grp'] == 'null' and (q['ty'] or 0) >= 4),
       'c_excluding_2020_windows': compare(lambda q: q['grp'] == 'null', lambda q: not (q['s0'] <= 2020 <= q['s0'] + 2))}
(HERE / 'matched_null.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
