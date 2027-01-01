"""Independent review check for C-20261231T2012Z-Q-060 (not part of the finding).
Is the 2023-to-2026 rise in between-conference variance itself distinguishable from sampling noise? Game bootstrap
within 2023 and within 2026 (independent), refitting ratings each rep, of V(R26, K26) - V(R23, K23) over the
finding's common-team set, at penalties 1.0 and 3.0; and the composition share in each order per rep.
1,000 reps, seed 20270101. Uses the finding's V() and data (not its output).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261231T2012Z-Q-060/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261231T2012Z-Q-060/composition.py'
code = src.read_text().split("\nout = {'by_penalty': {}}")[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
G, K, V, ridge = g['G'], g['K'], g['V'], g['ridge']
out = {}
for lam in (1.0, 3.0):
    R23f, _ = ridge(G[2023], {}, lam); R26f, _ = ridge(G[2026], {}, lam)
    T = sorted(t for t in R23f if t in R26f and K[2023].get(t) not in (None, 'FBS Independents') and K[2026].get(t) not in (None, 'FBS Independents'))
    rng = np.random.default_rng(20270101); D, A, B = [], [], []
    for _ in range(1000):
        R23, _ = ridge([G[2023][i] for i in rng.integers(0, len(G[2023]), len(G[2023]))], {}, lam)
        R26, _ = ridge([G[2026][i] for i in rng.integers(0, len(G[2026]), len(G[2026]))], {}, lam)
        TT = [t for t in T if t in R23 and t in R26]
        v23, v26 = V(R23, K[2023], TT)[0], V(R26, K[2026], TT)[0]; tot = v26 - v23; D.append(tot)
        if tot > 0:
            A.append((v26 - V(R26, K[2023], TT)[0]) / tot); B.append((V(R23, K[2026], TT)[0] - v23) / tot)
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]
    out[str(lam)] = {'rise_ci95': ci(D), 'share_rise_positive': round(float(np.mean(np.array(D) > 0)), 3), 'share_A_ci95': ci(A), 'share_B_ci95': ci(B)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
