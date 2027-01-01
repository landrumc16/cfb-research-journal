"""Desk B contrary checks for C-20270101T0808Z-Q-064 (one-score game share). 2025 never opened.
Run from the repository root: python3 -I research/autonomous/work/review-C-20270101T0808Z-Q-064/review.py
"""
import gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
S = list(range(2016, 2025)) + [2026]
def games(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs'] and 1 <= r['week'] <= 14]
    G = {}
    for r in rows:  # dedupe by unordered pair + week, independent of the site rule
        G.setdefault((r['week'], tuple(sorted((r['team'], r['opp'])))), abs(r['pf'] - r['pa']))
    kept = sum(1 for r in rows if r['site'] == 'home' or (r['site'] == 'neutral' and r['team'] < r['opp']))
    return np.array(list(G.values())), kept, len(rows)
out = {}
for s in S:
    m, kept, n = games(s)
    out[s] = {'games_pair_dedup': len(m), 'games_site_rule': kept, 'team_rows': n,
              'share_le7': round(float((m <= 7).mean()), 4), 'share_le8': round(float((m <= 8).mean()), 4),
              'share_le16': round(float((m <= 16).mean()), 4), 'median_margin': float(np.median(m))}
# 2026 vs 2022 difference, bootstrap both seasons
rng = np.random.default_rng(20270102)
a, b = games(2026)[0], games(2022)[0]
d = [float((a[rng.integers(0, len(a), len(a))] <= 8).mean() - (b[rng.integers(0, len(b), len(b))] <= 8).mean()) for _ in range(4000)]
res = {'by_season': out, 'diff_2026_minus_2022_le8': round(float((a <= 8).mean() - (b <= 8).mean()), 4),
       'diff_ci95': [round(float(np.percentile(d, q)), 4) for q in (2.5, 97.5)],
       'rank_2026_le7': sorted(S, key=lambda s: -out[s]['share_le7']).index(2026) + 1,
       'rank_2026_median_margin_smallest': sorted(S, key=lambda s: out[s]['median_margin']).index(2026) + 1}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
