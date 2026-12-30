"""Independent review checks for C-20261229T2012Z-Q-052 (not part of the finding).
1. Rating-penalty sensitivity: rebuild the finding's rows with weeks 1-7 ridge penalty 0.01 and 3.0 (finding 1.0) and
   recompute dMAE (fit 2019-2021, test 2022-2024) with the finding's evaluate().
2. dMAE by test season at the finding's penalty.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261229T2012Z-Q-052/review_checks.py
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T2012Z-Q-052/late_talent.py'
base = src.read_text().split('\nblocks = lambda rs')[0]
assert "ridge(A, {}, 1.0)" in base
out = {}
for lam in (0.01, 1.0, 3.0):
    g = {'__file__': str(src), '__name__': 'review'}; exec(compile(base.replace("ridge(A, {}, 1.0)", f"ridge(A, {{}}, {lam})", 1), str(src), 'exec'), g)
    rows, evaluate = g['rows'], g['evaluate']
    TR = [q for q in rows if q['s'] <= 2021]; TE = [q for q in rows if q['s'] >= 2022]
    dm, db, c, mae0 = evaluate(TR, TE)
    d = {'dMAE': round(dm, 4), 'MAE_base': round(mae0, 3), 'talent_coef_per_10pp': round(c, 3)}
    if lam == 1.0: d['by_test_season'] = {s: round(evaluate(TR, [q for q in TE if q['s'] == s])[0], 4) for s in (2022, 2023, 2024)}
    out[f'penalty_{lam}'] = d
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
