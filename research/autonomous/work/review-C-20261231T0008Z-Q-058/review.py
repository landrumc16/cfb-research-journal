"""Independent review of C-20261231T0008Z-Q-058 (desk B, 2026-12-31). Imports the finding's rows (not its output step).
Contrary checks: (1) Delta without 2024 and leave-one-season-out; (2) a season-clustered bootstrap (whole seasons
resampled) instead of (season, week) blocks; (3) number of seasons where the early gain exceeds the late gain.
2025 never loaded. Run from repo root: python3 -I research/autonomous/work/review-C-20261231T0008Z-Q-058/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261231T0008Z-Q-058/early_late.py'
code = src.read_text().split("\nE = [q for q in rows if q['w'] <= 8]")[0]; assert "(HERE / 'early_late.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows = g['rows']; S = sorted({q['s'] for q in rows})
def delta(R):
    e = [q['g'] for q in R if q['w'] <= 8]; l = [q['g'] for q in R if q['w'] >= 9]; return float(np.mean(e) - np.mean(l))
res = {'Delta_all': round(delta(rows), 4), 'Delta_without_2024': round(delta([q for q in rows if q['s'] != 2024]), 4),
       'leave_one_season_out': {s: round(delta([q for q in rows if q['s'] != s]), 4) for s in S},
       'per_season_Delta': {s: round(delta([q for q in rows if q['s'] == s]), 4) for s in S}}
res['seasons_early_gain_larger'] = sum(v < 0 for v in res['per_season_Delta'].values())
by = {s: [q for q in rows if q['s'] == s] for s in S}; rng = np.random.default_rng(20261231)
B = [delta([q for k in rng.integers(0, len(S), len(S)) for q in by[S[k]]]) for _ in range(2000)]
res['season_clustered_ci95'] = [round(float(np.percentile(B, 2.5)), 4), round(float(np.percentile(B, 97.5)), 4)]
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
