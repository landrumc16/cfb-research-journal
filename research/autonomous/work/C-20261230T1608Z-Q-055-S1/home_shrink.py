"""C-20261230T1608Z-Q-055-S1: out-of-sample value of shrinking the no-prior replay's in-season home edge toward a
training-season mean. Reuses C-20261228T0412Z-Q-044/predictability.py run() (patched only to keep h, d, site, margin).
Train 2016-2020, test 2021-2024 (2026 descriptive). 2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261230T1608Z-Q-055-S1/home_shrink.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\nnop = {s: run(s, False) for s in S}')[0]
old = "'am': abs(x['margin'])})"; assert old in code
code = code.replace(old, "'am': abs(x['margin']), 'h': h, 'd': m - h * x['hfa'], 'hfa': x['hfa'], 'margin': x['margin'], 's': s})", 1)
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
run, games, ridge = g['run'], g['games'], g['ridge']
TRS, TES = range(2016, 2021), range(2021, 2025)
P = {s: run(s, False) for s in list(TRS) + list(TES) + [2026]}
H0 = float(np.mean([ridge(games(s), {}, 3.0)[1] for s in TRS]))
LAMS = (0.0, 0.25, 0.5, 0.75, 1.0)
mae = lambda Q, lam: float(np.mean([abs(q['margin'] - ((lam * q['h'] + (1 - lam) * H0) * q['hfa'] + q['d'])) for q in Q]))
TR = [q for s in TRS for q in P[s]]; TE = [q for s in TES for q in P[s]]
pick = lambda Q: min(LAMS, key=lambda l: mae(Q, l))
lam = pick(TR); d = mae(TE, lam) - mae(TE, 1.0)
blk = lambda Q: list({(q['s'], q['w']): None for q in Q})
def groups(Q):
    b = defaultdict(list)
    for q in Q: b[(q['s'], q['w'])].append(q)
    return list(b.values())
gtr, gte = groups(TR), groups(TE); rng = np.random.default_rng(20261230); B = []; L = []
for _ in range(2000):
    a = [q for k in rng.integers(0, len(gtr), len(gtr)) for q in gtr[k]]; b = [q for k in rng.integers(0, len(gte), len(gte)) for q in gte[k]]
    l = pick(a); L.append(l); B.append(mae(b, l) - mae(b, 1.0))
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
out = {'H0_mean_full_season_home_edge_2016_2020': round(H0, 3), 'lambda_chosen': lam, 'lambda_bootstrap_share': {str(l): round(L.count(l) / len(L), 3) for l in LAMS},
       'n_train': len(TR), 'n_test': len(TE), 'MAE_test_original': round(mae(TE, 1.0), 4), 'MAE_test_shrunk': round(mae(TE, lam), 4), 'dMAE': round(d, 4), 'joint_ci95_dMAE': ci,
       'preregistered_verdict': 'supported' if ci[1] < 0 else 'contradicted' if ci[0] > 0 else 'inconclusive',
       'secondary': {'test_dMAE_by_lambda': {str(l): round(mae(TE, l) - mae(TE, 1.0), 4) for l in LAMS},
                     'train_MAE_by_lambda': {str(l): round(mae(TR, l), 4) for l in LAMS},
                     'season_2026_dMAE_by_lambda': {str(l): round(mae(P[2026], l) - mae(P[2026], 1.0), 4) for l in LAMS},
                     'mean_in_season_h_test': round(float(np.mean([q['h'] for q in TE if q['hfa']])), 3)}}
(HERE / 'home_shrink.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
