"""Independent review checks for C-20261229T0412Z-Q-049 (not part of the finding).
1. Recompute the 2026 relative risk counting Oregon State and Washington State as 'new' too: their label stays
   'Pac-12' from 2024 to 2026 although every other member of that conference changed.
2. Week-block bootstrap CI (2,000 reps, seed 20261230) for 2026's top-decile share in weeks 5-9 minus the all-game
   share, re-selecting the top decile each rep.
Uses misses.py's run() and rr() (not its output).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261229T0412Z-Q-049/review_checks.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T0412Z-Q-049/misses.py'
code = src.read_text().split('\nby = {}')[0]
old = "'new': int(x['home'] in new or x['away'] in new)})"; assert old in code
code = code.replace(old, "'new': int(x['home'] in new or x['away'] in new), 'teams': (x['home'], x['away'])})", 1)
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
run, rr = g['run'], g['rr']
P, new = run(2026)
EXTRA = {'Oregon State', 'Washington State'}
P2 = [dict(q, new=int(q['new'] or bool(set(q['teams']) & EXTRA))) for q in P]
v2, _, base2 = rr(P2)
rng = np.random.default_rng(20261230); B = []
for _ in range(2000):
    S = [P2[i] for i in rng.integers(0, len(P2), len(P2))]; v, _, _ = rr(S)
    if v is not None: B.append(v)
bl = defaultdict(list)
for q in P: bl[q['w']].append(q)
bl = list(bl.values()); W = []
for _ in range(2000):
    S = [q for k in rng.integers(0, len(bl), len(bl)) for q in bl[k]]; _, top, _ = rr(S)
    W.append(np.mean([q['w'] <= 9 for q in top]) - np.mean([q['w'] <= 9 for q in S]))
_, top, _ = rr(P)
out = {'with_oregon_state_washington_state': {'share_games': round(float(base2), 3), 'RR': round(float(v2), 3), 'ci95': [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]},
       'weeks_5_9_lean_2026': {'top_minus_all': round(float(np.mean([q['w'] <= 9 for q in top]) - np.mean([q['w'] <= 9 for q in P])), 3),
                               'ci95_week_block': [round(float(np.percentile(W, q)), 3) for q in (2.5, 97.5)]}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
