"""Independent review checks for C-20261216T1208Z-Q-017 (not part of the finding).
 1. Regression-to-the-mean baseline for the 'closing' descriptive: for the groups with talent >= 20 points above
    efficiency (and the reverse), compare the actual mean efficiency change with the change predicted by a model of
    next-season efficiency on this-season efficiency only (no talent), fitted on all pairs.
 2. Roster-turnover control: add next-season talent percentile (talent_{s+1}) to P1; does c (talent_s) survive?
Run from the repository root: python3 -I research/autonomous/work/review-C-20261216T1208Z-Q-017/review_checks.py
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261216T1208Z-Q-017/talent_gap.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ps = m.build()
# talent percentile for s+1 (same within-season percentile construction as the finding)
tal, _ = m.talent(); TP1 = {}
for s in m.SEASONS:
    eff = m.efficiency(s); common = [t for t in eff if (t, s) in tal]
    tp = m.pct({t: tal[(t, s)] for t in common})
    for t in common: TP1[(t, s)] = tp[t]
for p in ps: p['tal1'] = TP1[(p['team'], p['s'] + 1)]
y = np.array([p['eff1'] for p in ps]); e = np.array([p['eff'] for p in ps])
b0 = np.polyfit(e, y, 1)
out = {'pairs': len(ps), 'rtm_model_eff1_on_eff': {'slope': round(float(b0[0]), 4), 'intercept': round(float(b0[1]), 2)}}
for name, sel in (('talent_above_eff_by_20', lambda p: p['tal'] - p['eff'] >= 20), ('eff_above_talent_by_20', lambda p: p['tal'] - p['eff'] <= -20)):
    g = [p for p in ps if sel(p)]
    act = np.mean([p['eff1'] - p['eff'] for p in g]); rtm = np.mean([np.polyval(b0, p['eff']) - p['eff'] for p in g])
    out[name] = {'n': len(g), 'actual_mean_change': round(float(act), 2), 'predicted_by_regression_alone': round(float(rtm), 2),
                 'beyond_regression': round(float(act - rtm), 2)}
def fit2(pp):
    X = np.c_[np.ones(len(pp)), [p['eff'] for p in pp], [p['tal'] for p in pp], [p['tal1'] for p in pp]]
    return np.linalg.lstsq(X, np.array([p['eff1'] for p in pp]), rcond=None)[0]
b = fit2(ps); teams = sorted({p['team'] for p in ps}); by = defaultdict(list)
for p in ps: by[p['team']].append(p)
rng = np.random.default_rng(20261216); B = []
for _ in range(2000):
    B.append(fit2([p for i in rng.integers(0, len(teams), len(teams)) for p in by[teams[i]]]))
B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], 2.5)), 4), round(float(np.percentile(B[:, j], 97.5)), 4)]
out['P1_with_next_season_talent'] = {'b_eff': round(float(b[1]), 4), 'c_talent_s': round(float(b[2]), 4), 'ci95_c_talent_s': ci(2),
                                     'talent_s1': round(float(b[3]), 4), 'ci95_talent_s1': ci(3),
                                     'corr_talent_s_s1': round(float(np.corrcoef([p['tal'] for p in ps], [p['tal1'] for p in ps])[0, 1]), 3)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
