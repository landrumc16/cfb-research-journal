"""Independent review of C-20261225T0008Z-Q-035 (desk B, 2026-12-25). Imports the finding's code (not its output step).
Checks: (1) which team-seasons drop for missing talent and whether a team-name mismatch with the foundation causes it;
(2) the 'allowed' secondary with team fixed effects (within-team talent changes), without 2020, and with a Holm
correction across the three return outcomes. Regular seasons 2019-2024; 2025 never opened. Run from repo root:
python3 -I research/autonomous/work/review-C-20261225T0008Z-Q-035/review.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261225T0008Z-Q-035/talent.py'
code = src.read_text().split('\nprim = est(')[0]; assert "(HERE / 'talent.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, ST, fnd, blue4, power = g['rows'], g['ST'], g['fnd'], g['blue4'], g['power']
fnames = {t for t, _ in fnd}
dropped = []
for s in g['SEASONS']:
    for t in ST[s]:
        if blue4(t, s) is None:
            years = [y for y in range(s - 3, s + 1) if not (((fnd.get((t, y)) or {}).get('recruiting') or {}).get('players'))]
            dropped.append({'team': t, 's': s, 'name_in_foundation': t in fnames, 'classes_missing': years})
def fit_fe(rs, y):
    teams = sorted({r['team'] for r in rs}); ss = sorted({r['s'] for r in rs})
    X = np.array([[r['b4sd']] + [int(r['s'] == k) for k in ss[1:]] + [int(r['team'] == t) for t in teams] for r in rs], float)
    return np.linalg.lstsq(X, np.array([r[y] for r in rs], float), rcond=None)[0][0]
by = defaultdict(list)
for r in rows: by[r['team']].append(r)
tm = sorted(by)
def boot(f, rs, y):
    b = defaultdict(list)
    for r in rs: b[r['team']].append(r)
    k = sorted(b); rng = np.random.default_rng(20261225); B = []
    for _ in range(1000):
        S = []
        for j, i in enumerate(rng.integers(0, len(k), len(k))):
            S += [dict(r, team=f"{r['team']}#{j}") for r in b[k[i]]]
        B.append(f(S, y))
    return round(float(f(rs, y)), 4), [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)], B
res = {'n_rows': len(rows), 'dropped': dropped, 'n_dropped_name_mismatch': sum(not d['name_in_foundation'] for d in dropped)}
fe_pt, fe_ci, _ = boot(fit_fe, rows, 'ret_against'); res['ret_against_team_fe'] = {'coef_per_sd': fe_pt, 'ci95': fe_ci}
no20 = [r for r in rows if r['s'] != 2020]; f2 = lambda rs, y: g['fit'](rs, y)
p, c, _ = boot(f2, no20, 'ret_against'); res['ret_against_without_2020'] = {'coef_per_sd': p, 'ci95': c}
pv = {}
for y in ('ret_td', 'ret_for', 'ret_against'):
    pt, ci, B = boot(f2, rows, y); B = np.array(B)
    pv[y] = {'coef': pt, 'ci95': ci, 'boot_two_sided_p': round(float(min(1.0, 2 * min((B <= 0).mean(), (B >= 0).mean()))), 4)}
order = sorted(pv, key=lambda k: pv[k]['boot_two_sided_p'])
for i, k in enumerate(order): pv[k]['holm_adjusted_p'] = round(min(1.0, pv[k]['boot_two_sided_p'] * (3 - i)), 4)
res['three_outcomes'] = pv
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: v for k, v in res.items() if k != 'dropped'}, indent=1)); print(res['dropped'][:40])
# (3) corrected join: map special-teams names to the foundation's names and re-estimate all three outcomes
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'UL Monroe': 'ULM', 'Sam Houston': 'Sam Houston State'}
fixed = {}
for k, v in list(fnd.items()):
    fixed[k] = v
for (t, y), v in list(fnd.items()):
    for a, b in ALIAS.items():
        if t == b: fixed[(a, y)] = v
g['fnd'].clear(); g['fnd'].update(fixed)
code2 = src.read_text().split('\nprim = est(')[0].split("rows, drops = [], defaultdict(int)")[1]
g2 = dict(g); exec(compile("rows, drops = [], defaultdict(int)" + code2, str(src), 'exec'), g2)
rows2 = g2['rows']
res['corrected_join'] = {'n_rows': len(rows2), 'drops': dict(g2['drops']), 'aliases': ALIAS}
for y in ('ret_td', 'ret_for', 'ret_against'):
    pt, ci, _ = boot(lambda rs, yy: g2['fit'](rs, yy), rows2, y); res['corrected_join'][y] = {'coef_per_sd': pt, 'ci95': ci}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res['corrected_join'], indent=1))
