"""Independent review checks for C-20261227T0412Z-Q-038-S1 (not part of the finding).
Alternative splits with the finding's rows and evaluate() (not its output): (a) train 2017-2019 (2020 excluded),
test 2022-2024; (b) reverse: train 2022-2024, test 2017-2019; (c) train 2017-2021, test 2022-2024. Capped rest
difference R. Joint (season, week) block bootstrap with refitting, 2,000 reps, seed 20261228.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261227T0412Z-Q-038-S1/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261227T0412Z-Q-038-S1/oos_rest.py'
code = src.read_text().split('\ndef block(add):')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
rows, evaluate, blocks = g['rows'], g['evaluate'], g['blocks']
def run(trs, tes, seed=20261228):
    TR = [r for r in rows if r['s'] in trs]; TE = [r for r in rows if r['s'] in tes and r['margin'] != 0]
    dm, _, c, _ = evaluate(TR, TE, 'R'); btr, bte = blocks(TR), blocks(TE); rng = np.random.default_rng(seed); B = []
    for _ in range(2000):
        a = [r for k in rng.integers(0, len(btr), len(btr)) for r in btr[k]]; b = [r for k in rng.integers(0, len(bte), len(bte)) for r in bte[k]]
        B.append(evaluate(a, b, 'R')[0])
    return {'train': list(trs), 'test': list(tes), 'n_train': len(TR), 'n_test': len(TE), 'coef_per_7_days': round(c * 7, 3),
            'dMAE': round(dm, 4), 'joint_ci95_dMAE': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]}
out = {'a_train_2017_2019': run((2017, 2018, 2019), (2022, 2023, 2024)),
       'b_reverse_train_2022_2024_test_2017_2019': run((2022, 2023, 2024), (2017, 2018, 2019)),
       'c_train_2017_2021': run((2017, 2018, 2019, 2020, 2021), (2022, 2023, 2024))}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
