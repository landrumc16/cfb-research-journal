"""Independent review check for C-20270101T0412Z-Q-063 (not part of the finding).
Penalty sensitivity: the finding uses ridge penalty 1.0; the no-prior replay whose 2026 forecasts were weaker uses 3.0.
Recompute the finding's statistic (mean absolute week-to-week rating change for teams playing that week, weeks 5-14
transitions, FBS-vs-FBS regular season) at penalties 0.01, 1.0 and 3.0, per season, and the same divided by the SD of
end-of-season ratings at that penalty. Reuses games() and ridge() from the Q-025-S1 replay.
Run from the repository root: python3 -I research/autonomous/work/review-C-20270101T0412Z-Q-063/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; out = {}
for lam in (0.01, 1.0, 3.0):
    d = {}
    for s in S:
        G = games(s); R = {w: ridge([x for x in G if x['week'] < w], {}, lam)[0] for w in range(5, 16)}
        ch = []
        for w in range(5, 15):
            played = {x['home'] for x in G if x['week'] == w} | {x['away'] for x in G if x['week'] == w}
            ch += [abs(R[w + 1][t] - R[w][t]) for t in played if t in R[w] and t in R[w + 1]]
        sd = float(np.std(list(ridge(G, {}, lam)[0].values()), ddof=1))
        d[s] = {'mean_abs_change': round(float(np.mean(ch)), 3), 'relative_to_sd': round(float(np.mean(ch)) / sd, 4)}
    ref = [d[s]['mean_abs_change'] for s in S[:-1]]; rel = [d[s]['relative_to_sd'] for s in S[:-1]]
    out[str(lam)] = {'by_season': d, 'range_2016_2024': [min(ref), max(ref)], 'relative_range_2016_2024': [min(rel), max(rel)],
                     'rank_2026_low_to_high': 1 + sum(v < d[2026]['mean_abs_change'] for v in ref)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({l: {'2026': v['by_season'][2026], 'range': v['range_2016_2024'], 'rel_range': v['relative_range_2016_2024'], 'rank': v['rank_2026_low_to_high']} for l, v in out.items()}, indent=1))
