"""C-20261230T0808Z-Q-055: 10+ point favourites in the no-prior replay, home vs road, 2016-2024 and 2026, and the
replay's season-to-date home edge vs the full-season edge. Reuses C-20261228T0412Z-Q-044/predictability.py run(),
patched only to keep m, the site flag, the margin and h. 2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261230T0808Z-Q-055/favourites.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\nnop = {s: run(s, False) for s in S}')[0]
old = "'am': abs(x['margin'])})"; assert old in code
code = code.replace(old, "'am': abs(x['margin']), 'm': m, 'hfa': x['hfa'], 'margin': x['margin'], 'h': h})", 1)
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
S, run, games, ridge = g['S'], g['run'], g['games'], g['ridge']
out = {'by_season': {}}; keep = {}
for s in S:
    P = run(s, False)
    hf = [q for q in P if q['hfa'] == 1 and q['m'] >= 10]; rf = [q for q in P if q['hfa'] == 1 and q['m'] <= -10]
    keep[s] = hf
    _, hfull = ridge(games(s), {}, 3.0)
    out['by_season'][s] = {'home_fav_10': {'n': len(hf), 'R': round(float(np.mean([q['margin'] - q['m'] for q in hf])), 3), 'win_rate': round(float(np.mean([q['margin'] > 0 for q in hf])), 3)},
                           'road_fav_10': {'n': len(rf), 'R': round(float(np.mean([-(q['margin'] - q['m']) for q in rf])), 3), 'win_rate': round(float(np.mean([q['margin'] < 0 for q in rf])), 3)},
                           'mean_h_weeks_5_14': round(float(np.mean([q['h'] for q in P if q['hfa'] == 1])), 3), 'full_season_h': round(float(hfull), 3)}
bl = defaultdict(list)
for q in keep[2026]: bl[q['w']].append(q['margin'] - q['m'])
bl = list(bl.values()); rng = np.random.default_rng(20261230)
B = [np.mean([v for k in rng.integers(0, len(bl), len(bl)) for v in bl[k]]) for _ in range(2000)]
ci = [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
ref = [out['by_season'][s]['home_fav_10']['R'] for s in S[:-1]]; lo = min(ref); v = out['by_season'][2026]['home_fav_10']['R']
out |= {'R_home_2026': v, 'ci95_R_home_2026': ci, 'range_R_home_2016_2024': [lo, max(ref)],
        'preregistered_verdict': 'supported' if ci[1] < lo else 'contradicted' if v >= lo else 'inconclusive'}
(HERE / 'favourites.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, out['by_season'][s])
