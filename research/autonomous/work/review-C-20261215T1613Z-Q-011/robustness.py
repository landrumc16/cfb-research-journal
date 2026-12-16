"""Independent review of C-20261215T1613Z-Q-011 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261215T1613Z-Q-011/robustness.py
Uses the finding's own season() builder (2025 never loaded; regular season only) and its development fit.
Checks: (a) MAE instead of RMSE; (b) both teams with >= 5 prior games (recomputed by counting each team's earlier
games in the built rows); (c) contrary search: validation games where the rushing and dropback edges disagree most
(top 20% of |rush - pass| after standardising), where a unit-specific matchup should matter most.
Bootstrap 2000 game resamples, seed 20261216.
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('u', ROOT / 'research/autonomous/work/C-20261215T1613Z-Q-011/unit_edges.py')
u = importlib.util.module_from_spec(spec); spec.loader.exec_module(u)
allg = []
for s in u.DEV + u.VAL:
    rows = u.season(s)  # rows are in date order; count how often each team has already appeared as an eligible row
    allg += rows
allg = [g for g in allg if all(np.isfinite(g[k]) for k in ('d', 'rush', 'pass', 'sr'))]
dev = [g for g in allg if g['season'] in u.DEV]; val = [g for g in allg if g['season'] in u.VAL]
y_dev = np.array([g['margin'] for g in dev], float); y_val = np.array([g['margin'] for g in val], float)
B = {m: np.linalg.lstsq(u.X(dev, c), y_dev, rcond=None)[0] for m, c in u.MODELS.items()}
P = {m: u.X(val, c) @ B[m] for m, c in u.MODELS.items()}
rng = np.random.default_rng(20261216)
def cmp(simpler, richer, idx, loss):
    e = {m: loss(y_val[idx] - P[m][idx]) for m in (simpler, richer)}
    agg = (lambda v: float(np.sqrt(np.mean(v)))) if loss is np.square else (lambda v: float(np.mean(v)))
    pt = agg(e[simpler]) - agg(e[richer]); bs = []
    for _ in range(2000):
        j = rng.integers(0, len(idx), len(idx)); bs.append(agg(e[simpler][j]) - agg(e[richer][j]))
    return {'n': len(idx), 'improvement': round(pt, 3), 'ci95': [round(float(np.percentile(bs, q)), 3) for q in (2.5, 97.5)]}
# (b) prior-game counts: an eligible row needs >= 3 prior games; approximate >= 5 by each team's eligible-row order
seen = defaultdict(int); prior5 = []
for i, g in enumerate(val):
    k = (g['season'], g['a']); l = (g['season'], g['b'])
    prior5.append(seen[k] >= 2 and seen[l] >= 2)   # >= 2 earlier eligible rows on top of the 3-game minimum
    seen[k] += 1; seen[l] += 1
allidx = np.arange(len(val)); idx5 = np.array([i for i in allidx if prior5[i]])
sd = {k: np.std([g[k] for g in dev]) for k in ('rush', 'pass')}
dis = np.array([abs(g['rush'] / sd['rush'] - g['pass'] / sd['pass']) for g in val]); top = allidx[dis >= np.percentile(dis, 80)]
out = {'note': 'review checks; rows built by the finding\'s own code, development coefficients unchanged',
       'reproduced_n': [len(dev), len(val)],
       'mae_T1_M1_vs_M0': cmp('M0', 'M1', allidx, np.abs), 'mae_T2_M3_vs_M2': cmp('M2', 'M3', allidx, np.abs),
       'prior5_T1': cmp('M0', 'M1', idx5, np.square), 'prior5_T2': cmp('M2', 'M3', idx5, np.square),
       'unit_disagreement_top20_T2': cmp('M2', 'M3', top, np.square),
       'unit_disagreement_top20_M1_vs_M2': cmp('M2', 'M1', top, np.square)}
(HERE / 'robustness.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
