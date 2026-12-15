"""Post-hoc (after the preregistered result; no verdict). (a) Same unique-R^2 ranking with raw gaps (not residualised on
the forecast). (b) Correlations among the four surprises (overlap between passing success and turnovers: an
interception is an unsuccessful dropback). (c) Passing success and turnovers combined vs separately.
Run: python3 -I research/autonomous/work/C-20261215T2010Z-Q-018/posthoc_sensitivity.py
"""
import importlib.util, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / 'miss_units.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
games, _ = m.load(); X = m.design(games); n = len(games)
pred = np.array([g['pred'] for g in games]); miss = np.array([g['actual'] for g in games]) - pred
_, _, _, _, S = m.fit(np.arange(n), X, pred, miss)
def uniq(Z, units):
    def r2(us):
        M = np.c_[np.ones(n)] if not us else np.c_[np.ones(n), np.column_stack([Z[u] for u in us])]
        b = np.linalg.lstsq(M, miss, rcond=None)[0]; return 1 - (miss - M @ b).var() / miss.var()
    f = r2(units); return round(f, 3), {u: round(f - r2([v for v in units if v != u]), 3) for u in units}
raw = {u: (X[u] - X[u].mean()) / X[u].std(ddof=1) for u in m.UNITS}
C = np.corrcoef(np.column_stack([S[u] for u in m.UNITS]).T)
out = {'note': 'post-hoc', 'games': n,
       'raw_gaps_r2_and_unique': uniq(raw, m.UNITS),
       'surprise_correlations': {f'{a}~{b}': round(float(C[i, j]), 3) for i, a in enumerate(m.UNITS) for j, b in enumerate(m.UNITS) if i < j},
       'r2_pass_plus_to_only': uniq(S, ['pass', 'to'])[0], 'r2_rush_plus_rz_only': uniq(S, ['rush', 'rz'])[0]}
(HERE / 'posthoc_sensitivity.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
