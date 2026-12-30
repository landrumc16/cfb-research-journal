"""Independent review checks for C-20261230T0412Z-Q-054 (not part of the finding).
1. Rating-penalty sensitivity: rebuild rows with penalty 0.01 and 3.0 for both the frozen and weekly ratings
   (finding: 1.0) and recompute both gains and Delta (fit 2019-2021, test 2022-2024) with the finding's gain().
2. Delta by test season at penalty 1.0.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261230T0412Z-Q-054/review_checks.py
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261230T0412Z-Q-054/compare.py'
base = src.read_text().split('\nTR = [q for q in rows')[0]
assert base.count("{}, 1.0") == 2
out = {}
for lam in (0.01, 1.0, 3.0):
    g = {'__file__': str(src), '__name__': 'review'}; exec(compile(base.replace("{}, 1.0", "{}, " + str(lam)), str(src), 'exec'), g)
    rows, gain = g['rows'], g['gain']
    TR = [q for q in rows if q['s'] <= 2021]; TE = [q for q in rows if q['s'] >= 2022]
    gf, mf = gain(TR, TE, 'f'); gw, mw = gain(TR, TE, 'k')
    d = {'n_test': len(TE), 'gain_frozen': round(gf, 4), 'gain_weekly': round(gw, 4), 'Delta': round(gf - gw, 4), 'MAE_frozen_base': round(mf, 3), 'MAE_weekly_base': round(mw, 3)}
    if lam == 1.0:
        d['Delta_by_test_season'] = {s: round(gain(TR, [q for q in TE if q['s'] == s], 'f')[0] - gain(TR, [q for q in TE if q['s'] == s], 'k')[0], 4) for s in (2022, 2023, 2024)}
    out[f'penalty_{lam}'] = d
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
