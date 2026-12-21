"""Independent review of C-20261221T0010Z-Q-001-S2 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261221T0010Z-Q-001-S2/drive_plays_check.py
Tests a benign explanation for drive_plays > 1.2 x plays: per production src/cfb_analytics/v8_sources.py, 'plays' counts
only rush/pass/fumble scrimmage plays outside garbage time (|margin| > 38/28/22 in quarters 2/3/4), while 'drive_plays'
sums each drive's own play count (all plays, garbage time included). If so, the excess should concentrate in lopsided
games. Same eligibility as the finding (2016-2024 regular season, FBS vs FBS, has_plays, >= 30 rush + dropback); 2025 not
loaded. Reports the share of rows with ratio > 1.2 by final-margin band, and the median ratio by band.
"""
import gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
bands = [(0, 8), (9, 16), (17, 24), (25, 34), (35, 200)]
R = {b: [] for b in bands}
for s in range(2016, 2025):
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        o = r.get('off') or {}
        if not (r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
                and (o.get('rush') or 0) + (o.get('db') or 0) >= 30 and o.get('plays') and o.get('drive_plays')): continue
        m = abs(r['pf'] - r['pa'])
        for b in bands:
            if b[0] <= m <= b[1]: R[b].append(o['drive_plays'] / o['plays'])
out = {'note': 'review check; production definitions read 2026-12-21', 'by_final_margin': {
    f'{a}-{b}': {'rows': len(v), 'share_ratio_gt_1_2': round(float(np.mean(np.array(v) > 1.2)), 3), 'median_ratio': round(float(np.median(v)), 3)}
    for (a, b), v in R.items()}}
allv = np.concatenate([np.array(v) for v in R.values()])
out['all'] = {'rows': int(len(allv)), 'share_ratio_gt_1_2': round(float(np.mean(allv > 1.2)), 3)}
(HERE / 'drive_plays_check.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
