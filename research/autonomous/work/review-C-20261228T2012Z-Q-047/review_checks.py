"""Independent review checks for C-20261228T2012Z-Q-047 (not part of the finding).
For games with a season-to-date margin gap of 10+ points (the finding's season() records, not its output):
(a) 2026 upset rate with a week-block bootstrap CI (2,000 reps, seed 20261229); (b) per season, the share of these
games in which the lower team was at home, and the upset rate separately for lower team at home and away, to test
whether 2026's higher rate comes from more upset-prone home underdogs (2026's home edge was the largest estimate).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261228T2012Z-Q-047/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T2012Z-Q-047/upsets.py'
code = src.read_text().split('\nD = {s: season(s) for s in S}')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
S, season = g['S'], g['season']
U = lambda G: round(float(np.mean([x['upset'] for x in G])), 3) if G else None
out = {}
for s in S:
    G = [x for x in season(s) if x['gap'] >= 10]
    H = [x for x in G if x['lower_site'] == 'home']; A = [x for x in G if x['lower_site'] == 'away']
    out[s] = {'n': len(G), 'share_lower_at_home': round(len(H) / len(G), 3), 'U_all': U(G), 'U_lower_home': U(H), 'n_lower_home': len(H), 'U_lower_away': U(A), 'n_lower_away': len(A)}
G = [x for x in season(2026) if x['gap'] >= 10]; bl = defaultdict(list)
for x in G: bl[x['w']].append(x)
bl = list(bl.values()); rng = np.random.default_rng(20261229)
B = [np.mean([x['upset'] for k in rng.integers(0, len(bl), len(bl)) for x in bl[k]]) for _ in range(2000)]
out['ci95_U_gap10_2026'] = [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out))
