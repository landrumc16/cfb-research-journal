"""Independent review check for C-20261228T1212Z-Q-044-S1 (not part of the finding).
In the no-prior replay (predictability.py's run(), patched only to keep predicted margin m), for games forecast by
14+ points in weeks 5-14: the share won by the forecast underdog (upset rate) per season, and split weeks 5-8 vs 9-14,
to see whether 2026's weak confident forecasts come from early-season rating noise or persist late.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261228T1212Z-Q-044-S1/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\nnop = {s: run(s, False) for s in S}')[0]
old = "'am': abs(x['margin'])})"; assert old in code
code = code.replace(old, "'am': abs(x['margin']), 'm': m})", 1)
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
S, run = g['S'], g['run']
out = {}
for s in S:
    P = [q for q in run(s, False) if abs(q['m']) >= 14]
    up = lambda Q: round(float(np.mean([(q['m'] > 0) != bool(q['y']) for q in Q])), 3) if Q else None
    E = [q for q in P if q['w'] <= 8]; L = [q for q in P if q['w'] >= 9]
    out[s] = {'n_14plus': len(P), 'upset_rate': up(P), 'n_w5_8': len(E), 'upset_w5_8': up(E), 'n_w9_14': len(L), 'upset_w9_14': up(L)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out))
