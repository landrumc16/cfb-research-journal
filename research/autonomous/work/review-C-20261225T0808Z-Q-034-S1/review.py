"""Independent review of C-20261225T0808Z-Q-034-S1 (desk B, 2026-12-25). Imports the finding's code (not its output
step), then (1) corrects the team-name join with the foundation (App State, Miami, UL Monroe, Sam Houston) and re-runs
analyse() with the finding's season-block bootstrap; (2) a team-clustered bootstrap of the primary coefficient (teams
resampled, calibration refitted) as an alternative to six season blocks; (3) leave-one-season-out coefficients.
Regular season only; 2025 never opened. Run from repo root:
python3 -I research/autonomous/work/review-C-20261225T0808Z-Q-034-S1/review.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261225T0808Z-Q-034-S1/talent_gap.py'
code = src.read_text().split('\nbase = analyse(rows)')[0]; assert "(HERE / 'talent_gap.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, analyse, fnd, blue4 = g['rows'], g['analyse'], g['fnd'], g['blue4']
orig_n = analyse(rows)['n_games']
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'UL Monroe': 'ULM', 'Sam Houston': 'Sam Houston State'}
for (t, y), v in list(fnd.items()):
    for a, b in ALIAS.items():
        if t == b: fnd[(a, y)] = v
for r in rows:
    bh, ba = (blue4(r['home'], r['s']), blue4(r['away'], r['s'])) if r['s'] >= 2019 else (None, None)
    r['T'] = None if None in (bh, ba) else bh - ba
base = analyse(rows)
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
ss = sorted(by); rng = np.random.default_rng(20261225); B = defaultdict(list)
for _ in range(2000):
    a = analyse([r for k in rng.integers(0, len(ss), len(ss)) for r in by[ss[k]]])
    for k, v in a.items():
        if isinstance(v, float): B[k].append(v)
ci = {k: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)] for k, v in B.items()}
# team-clustered bootstrap: resample teams; a game enters with its home team's draws
byteam = defaultdict(list)
for r in rows: byteam[r['home']].append(r)
tm = sorted(byteam); rng = np.random.default_rng(20261225); BT = []
for _ in range(1000):
    BT.append(analyse([r for k in rng.integers(0, len(tm), len(tm)) for r in byteam[tm[k]]])['coef_per_10pp'])
res = {'original_n_games': orig_n, 'corrected': {k: (round(v, 3) if isinstance(v, float) else v) for k, v in base.items()} | {'ci95_season_block': ci},
       'corrected_team_clustered_ci95_coef_per_10pp': [round(float(np.percentile(BT, 2.5)), 3), round(float(np.percentile(BT, 97.5)), 3)],
       'leave_one_season_out_coef_per_10pp': {s: round(analyse([r for r in rows if r['s'] != s])['coef_per_10pp'], 3) for s in range(2019, 2025)},
       'aliases': ALIAS}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
