"""Independent review check for C-20261231T0412Z-Q-057 (not part of the finding).
Order dependence: the finding's share swaps structure while holding 2026 ratings. The reverse order holds 2023
ratings and applies the 2026 structure (2026 conference-mates and 2026 game counts and non-conference opponents):
share_rev = (V(R23, 2026 structure) - V23) / (V26 - V23). Uses the finding's common set, ss() and data (not output).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261231T0412Z-Q-057/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261231T0412Z-Q-057/counterfactual.py'
code = src.read_text().split("\nout = {'common_teams'")[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
G, K, C, common, ss, ridge = g['G'], g['K'], g['C'], g['common'], g['ss'], g['ridge']
out = {}
for lam in (0.01, 1.0, 3.0):
    R23, _ = ridge(G[2023], {}, lam); R26, _ = ridge(G[2026], {}, lam)
    v = lambda R, st, cnt: float(np.var([ss(t, R, st, cnt) for t in common], ddof=1))
    V23, V26 = v(R23, K[2023], C[2023]), v(R26, K[2026], C[2026])
    Vcf, Vrev = v(R26, K[2023], C[2026]), v(R23, K[2026], C[2026])
    out[str(lam)] = {'V23': round(V23, 3), 'V26': round(V26, 3), 'share_forward_finding': round((V26 - Vcf) / (V26 - V23), 3),
                     'V_2023_ratings_2026_structure': round(Vrev, 3), 'share_reverse': round((Vrev - V23) / (V26 - V23), 3)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
