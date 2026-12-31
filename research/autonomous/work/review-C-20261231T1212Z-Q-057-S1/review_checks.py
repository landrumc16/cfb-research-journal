"""Independent review check for C-20261231T1212Z-Q-057-S1 (not part of the finding).
Sampling uncertainty of the uncorrected conference spread B at penalty 1.0: game bootstrap within 2026, 2024 and 2017
(the three highest seasons), refitting ratings each rep, and the 2026-minus-2024 and 2026-minus-2017 differences
(independent resamples). 1,000 reps, seed 20270101. Uses the finding's cmeans() and spread() (not its output).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261231T1212Z-Q-057-S1/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261231T1212Z-Q-057-S1/conf_spread.py'
code = src.read_text().split("\nout = {'by_penalty': {}}")[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
games, conf, cmeans, spread = g['games'], g['conf'], g['cmeans'], g['spread']
rng = np.random.default_rng(20270101); B = {}
for s in (2017, 2024, 2026):
    G, cf = games(s), conf(s); B[s] = [spread(cmeans([G[i] for i in rng.integers(0, len(G), len(G))], cf, 1.0)) for _ in range(1000)]
ci = lambda v: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]
out = {str(s): {'B_point': round(spread(cmeans(games(s), conf(s), 1.0)), 3), 'ci95': ci(B[s])} for s in B}
out['diff_2026_minus_2024'] = ci(np.array(B[2026]) - np.array(B[2024])); out['diff_2026_minus_2017'] = ci(np.array(B[2026]) - np.array(B[2017]))
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
