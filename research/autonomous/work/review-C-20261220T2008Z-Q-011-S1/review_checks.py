"""Independent review check for C-20261220T2008Z-Q-011-S1 (not part of the finding).
Alternative toss-up definition: validation games whose M2 predicted margin (overall success-rate model, with home term,
fitted on all 2016-2021 development games) is within 3 points. Same statistic RMSE(M2) - RMSE(M3), 2,000 resamples.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261220T2008Z-Q-011-S1/review_checks.py
"""
import importlib.util, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('u', ROOT / 'research/autonomous/work/C-20261215T1613Z-Q-011/unit_edges.py')
u = importlib.util.module_from_spec(spec); spec.loader.exec_module(u)
allg = [g for s in u.DEV + u.VAL for g in u.season(s)]
allg = [g for g in allg if all(np.isfinite(g[k]) for k in ('d', 'rush', 'pass', 'sr'))]
dev = [g for g in allg if g['season'] in u.DEV]; val = [g for g in allg if g['season'] in u.VAL]
yd = np.array([g['margin'] for g in dev], float)
B = {m: np.linalg.lstsq(u.X(dev, c), yd, rcond=None)[0] for m, c in u.MODELS.items()}
p2 = u.X(val, u.MODELS['M2']) @ B['M2']
sub = [g for g, p in zip(val, p2) if abs(p) < 3]
y = np.array([g['margin'] for g in sub], float)
e = {m: (y - u.X(sub, u.MODELS[m]) @ B[m]) ** 2 for m in ('M2', 'M3')}
imp = lambda i: float(np.sqrt(e['M2'][i].mean()) - np.sqrt(e['M3'][i].mean()))
rng = np.random.default_rng(20261220); n = len(sub)
bs = [imp(rng.integers(0, n, n)) for _ in range(2000)]
out = {'definition': '|M2 predicted margin| < 3', 'games': n, 'improvement_M3_over_M2': round(imp(np.arange(n)), 3),
       'ci95': [round(float(np.percentile(bs, q)), 3) for q in (2.5, 97.5)]}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
