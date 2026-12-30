"""Independent review of C-20261230T0808Z-Q-055 (desk B, 2026-12-30). Imports the finding's patched run() (not its
output step). Contrary check of the 'home edge too large' reading without selecting on forecast size: mean residual
(actual - predicted home margin) over ALL true-home-site games in weeks 5-14, per season, and over neutral-site games
as a control. If the in-season home edge is too large, home-site residuals should be negative and neutral ones near 0.
Regular season FBS-vs-FBS; 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261230T0808Z-Q-055/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261230T0808Z-Q-055/favourites.py'
code = src.read_text().split("\nout = {'by_season': {}}; keep = {}")[0]; assert "(HERE / 'favourites.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
S, run = g['S'], g['run']; res = {}
for s in S:
    P = run(s, False); H = [q['margin'] - q['m'] for q in P if q['hfa'] == 1]; N = [q['margin'] - q['m'] for q in P if q['hfa'] == 0]
    rng = np.random.default_rng(20261230); v = np.array(H); B = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    res[s] = {'home_site_n': len(H), 'home_site_mean_residual': round(float(v.mean()), 3), 'ci95': [round(float(np.percentile(B, 2.5)), 3), round(float(np.percentile(B, 97.5)), 3)],
              'neutral_n': len(N), 'neutral_mean_residual': round(float(np.mean(N)), 3) if N else None}
res['seasons_home_residual_negative_2016_2024'] = sum(res[s]['home_site_mean_residual'] < 0 for s in S if s != 2026)
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
