"""POST-HOC (not preregistered) for C-20261231T0412Z-Q-057: the same three variances divided by the variance of the
common teams' ratings in the season whose ratings are used, to remove differences in rating scale and noise between the
2023 and 2026 fits. Imports counterfactual.py's setup (not its output). 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20261231T0412Z-Q-057/posthoc_scale.py
"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; src = HERE / 'counterfactual.py'
code = src.read_text().split("\nout = {'common_teams'")[0]; assert "(HERE / 'counterfactual.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
G, K, C, common, ss, ridge = g['G'], g['K'], g['C'], g['common'], g['ss'], g['ridge']
out = {'label': 'post-hoc, not preregistered', 'by_penalty': {}}
for lam in (0.01, 1.0, 3.0):
    R23, _ = ridge(G[2023], {}, lam); R26, _ = ridge(G[2026], {}, lam)
    vr23 = float(np.var([R23[t] for t in common], ddof=1)); vr26 = float(np.var([R26[t] for t in common], ddof=1))
    v = lambda R, st, cnt: float(np.var([ss(t, R, st, cnt) for t in common], ddof=1))
    a, b, c = v(R23, K[2023], C[2023]) / vr23, v(R26, K[2026], C[2026]) / vr26, v(R26, K[2023], C[2026]) / vr26
    out['by_penalty'][str(lam)] = {'rating_var_2023': round(vr23, 2), 'rating_var_2026': round(vr26, 2), 'V23_rel': round(a, 4), 'V26_rel': round(b, 4), 'Vcf_rel': round(c, 4),
                                   'realignment_share_rel': round((b - c) / (b - a), 3) if b > a else None}
(HERE / 'posthoc_scale.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
