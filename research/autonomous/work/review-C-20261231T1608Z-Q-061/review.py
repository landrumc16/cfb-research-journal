"""Independent review of C-20261231T1608Z-Q-061 (desk B, 2027-01-01). Imports the finding's rows (not its output step).
Contrary checks: (1) the fixed home edge H0 computed from full-season edges at ridge penalties 0.01 and 3.0 instead of
1.0, re-evaluating models H and HT against A and T on the same train/test split; (2) consistency of the talent-only
gain with C-20261230T0412Z-Q-054 (same rows). 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261231T1608Z-Q-061/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261231T1608Z-Q-061/combined.py'
code = src.read_text().split("\nTR = [q for q in rows if q['s'] <= 2021]")[0]; assert "(HERE / 'combined.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, games, ridge, fit_eval = g['rows'], g['games'], g['ridge'], g['fit_eval']
TR = [q for q in rows if q['s'] <= 2021]; TE = [q for q in rows if q['s'] >= 2022]
res = {}
for lam in (0.01, 1.0, 3.0):
    full = {s: float(ridge(games(s), {}, lam)[1]) for s in range(2016, 2025)}
    for q in rows: q['kH'] = float(np.mean([full[t] for t in range(2016, q['s'])])) * q['hfa'] + q['dk']
    r = fit_eval(TR, TE)
    res[str(lam)] = {'MAE': {m: round(v[0], 4) for m, v in r.items()}, 'gain_H': round(r['H'][0] - r['A'][0], 4), 'gain_HT': round(r['HT'][0] - r['A'][0], 4),
                     'HT_minus_T': round(r['HT'][0] - r['T'][0], 4)}
q54 = json.load(open(ROOT / 'research/autonomous/work/C-20261230T0412Z-Q-054/compare.json'))
res['consistency_talent_gain_Q054_weekly'] = q54['gain_weekly']
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
