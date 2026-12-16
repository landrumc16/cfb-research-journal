"""Post-hoc (after the preregistered result; no verdict). A noisy single-season efficiency lets talent act as a second
measure of true strength, which would make c > 0 without any 'closing'. Check: add efficiency in s-1 to P1
(eff_{s+1} ~ eff_s + eff_{s-1} + talent_s), pairs with s >= 2020. Team-clustered bootstrap 2000, seed 20261216.
Run: python3 -I research/autonomous/work/C-20261216T1208Z-Q-017/posthoc_two_season.py
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / 'talent_gap.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ps = m.build(); E = {(p['team'], p['s']): p['eff'] for p in ps}
E.update({(p['team'], p['s'] + 1): p['eff1'] for p in ps})
rows = [dict(p, eff0=E[(p['team'], p['s'] - 1)]) for p in ps if (p['team'], p['s'] - 1) in E]
def fit(rs, cols):
    y = np.array([r['eff1'] for r in rs]); X = np.c_[np.ones(len(rs)), np.column_stack([[r[c] for r in rs] for c in cols])]
    return np.linalg.lstsq(X, y, rcond=None)[0][1:]
teams = sorted({r['team'] for r in rows}); by = defaultdict(list)
for r in rows: by[r['team']].append(r)
rng = np.random.default_rng(20261216); B = []
for _ in range(2000):
    b = [r for i in rng.integers(0, len(teams), len(teams)) for r in by[teams[i]]]; B.append(fit(b, ['eff', 'eff0', 'tal']))
B = np.array(B); pt = fit(rows, ['eff', 'eff0', 'tal']); same = fit(rows, ['eff', 'tal'])
out = {'note': 'post-hoc', 'pairs': len(rows), 'coef_one_season_model_same_rows': {'eff': round(float(same[0]), 4), 'tal': round(float(same[1]), 4)},
       'coef_two_season_model': {'eff': round(float(pt[0]), 4), 'eff_prev': round(float(pt[1]), 4), 'tal': round(float(pt[2]), 4)},
       'ci95_tal_two_season': [round(float(np.percentile(B[:, 2], q)), 4) for q in (2.5, 97.5)],
       'ci95_eff_prev': [round(float(np.percentile(B[:, 1], q)), 4) for q in (2.5, 97.5)]}
(HERE / 'posthoc_two_season.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
