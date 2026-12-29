"""Independent review of C-20261229T0008Z-Q-048 (desk B, 2026-12-29). Same game selection as the finding (team-games,
regular season FBS-vs-FBS, one row per game). Contrary checks: (1) all seasons restricted to weeks 1-14, matching 2026
coverage (earlier seasons include week 15-16 conference championship games, which are same-conference games); (2) SD
of margin divided by mean total points per game for each game type, addressing the lower 2026 scoring. 2025 never
opened. Run from repo root: python3 -I research/autonomous/work/review-C-20261229T0008Z-Q-048/review.py
"""
import gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
S = list(range(2016, 2025)) + [2026]
def games(s):
    assert s != 2025
    out = []
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] != 'regular' or not (r['team_fbs'] and r['opp_fbs']): continue
        if r['site'] == 'home' or (r['site'] == 'neutral' and r['team'] < r['opp']):
            out.append((int(r['team_conf'] == r['opp_conf'] and r['team_conf'] != 'FBS Independents'), r['pf'] - r['pa'], r['pf'] + r['pa'], r['week']))
    return out
G = {s: games(s) for s in S}; res = {'by_season': {}}
for s in S:
    d = {}
    for k, name in ((1, 'conference'), (0, 'non_conference')):
        a = [x for x in G[s] if x[0] == k]; w = [x for x in a if x[3] <= 14]
        d[name] = {'sd_weeks_1_14': round(float(np.std([x[1] for x in w], ddof=1)), 3), 'n_weeks_1_14': len(w),
                   'sd_over_total_points': round(float(np.std([x[1] for x in a], ddof=1) / np.mean([x[2] for x in a])), 4)}
    res['by_season'][s] = d
for name in ('conference', 'non_conference'):
    for key in ('sd_weeks_1_14', 'sd_over_total_points'):
        ref = [res['by_season'][s][name][key] for s in S[:-1]]; v = res['by_season'][2026][name][key]
        res[f'{name}_{key}'] = {'2026': v, 'range_2016_2024': [min(ref), max(ref)], 'below_min': v < min(ref)}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: v for k, v in res.items() if k != 'by_season'}, indent=1))
