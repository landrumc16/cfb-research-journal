"""C-20261227T0808Z-Q-043: FBS home edge per regular season 2016-2024 and 2026 from a ridge rating fit. Reuses
games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py (not its output). 2025 never loaded. Preregistered.
Run from the repository root: python3 -I research/autonomous/work/C-20261227T0808Z-Q-043/hfa.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert '.write_text(' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; out = {'by_season': {}}
for s in S:
    G = games(s); _, h = ridge(G, {}, 1.0); rng = np.random.default_rng(20261227); B = []
    for _ in range(2000):
        B.append(ridge([G[i] for i in rng.integers(0, len(G), len(G))], {}, 1.0)[1])
    H = [x for x in G if x['hfa'] == 1]
    out['by_season'][s] = {'games': len(G), 'home_site_games': len(H), 'home_edge': round(float(h), 2), 'ci95': [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)],
                           'raw_home_win_rate': round(float(np.mean([x['margin'] > 0 for x in H])), 3), 'raw_mean_home_margin': round(float(np.mean([x['margin'] for x in H])), 2)}
ref = [out['by_season'][s]['home_edge'] for s in S[:-1]]; ref20 = [out['by_season'][s]['home_edge'] for s in S[:-1] if s != 2020]
v = out['by_season'][2026]; lo, hi = min(ref), max(ref)
verdict = 'supported' if (v['ci95'][0] > hi or v['ci95'][1] < lo) else 'contradicted' if lo <= v['home_edge'] <= hi else 'inconclusive'
out |= {'range_2016_2024': [lo, hi], 'range_without_2020': [min(ref20), max(ref20)], 'mean_2016_2024': round(float(np.mean(ref)), 2), 'preregistered_verdict': verdict}
(HERE / 'hfa.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
