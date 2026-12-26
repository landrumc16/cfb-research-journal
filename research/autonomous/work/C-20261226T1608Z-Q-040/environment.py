"""C-20261226T1608Z-Q-040: 2026 FBS regular-season scoring environment against 2016-2024. Descriptive.
Regular season, FBS vs FBS team-game rows; 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261226T1608Z-Q-040/environment.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = list(range(2016, 2025)) + [2026]
def load(s):
    assert s != 2025
    return [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
def metrics(R):
    P = [r for r in R if r.get('off') and r['off'].get('plays')]; D = [r for r in R if r.get('off') and r['off'].get('drives')]
    return {'points_per_game': float(np.mean([r['pf'] for r in R])), 'plays_per_game': float(np.mean([r['off']['plays'] for r in P])),
            'points_per_drive': sum(r['off']['drive_pts'] for r in D) / sum(r['off']['drives'] for r in D),
            'explosive_rate': sum(r['off']['expl'] for r in P) / sum(r['off']['plays'] for r in P)}
data = {s: load(s) for s in SEASONS}
val = {s: metrics(data[s]) for s in SEASONS}
cov = {s: {'team_games': len(data[s]), 'no_play_data': sum(1 for r in data[s] if not (r.get('off') and r['off'].get('plays'))),
           'no_drive_data': sum(1 for r in data[s] if not (r.get('off') and r['off'].get('drives'))), 'weeks': [min(r['week'] for r in data[s]), max(r['week'] for r in data[s])]} for s in SEASONS}
games = defaultdict(list)
for r in data[2026]: games[r['game_id']].append(r)
G = list(games.values()); rng = np.random.default_rng(20261226); B = defaultdict(list)
for _ in range(2000):
    m = metrics([r for k in rng.integers(0, len(G), len(G)) for r in G[k]])
    for k, v in m.items(): B[k].append(v)
ref = [s for s in SEASONS if s != 2026]; ref_no20 = [s for s in ref if s != 2020]
out = {'by_season': {s: {k: round(v, 4) for k, v in val[s].items()} for s in SEASONS}, 'coverage': cov, 'metrics': {}}
notable = 0
for k in val[2026]:
    lo, hi = min(val[s][k] for s in ref), max(val[s][k] for s in ref); v = val[2026][k]
    lo2, hi2 = min(val[s][k] for s in ref_no20), max(val[s][k] for s in ref_no20)
    rank = 1 + sum(val[s][k] > v for s in ref)
    nb = v < lo or v > hi; notable += nb
    out['metrics'][k] = {'value_2026': round(v, 4), 'ci95_2026': [round(float(np.percentile(B[k], q)), 4) for q in (2.5, 97.5)],
                         'range_2016_2024': [round(lo, 4), round(hi, 4)], 'notable': bool(nb), 'rank_high_to_low_of_10': rank,
                         'range_without_2020': [round(lo2, 4), round(hi2, 4)], 'notable_without_2020': bool(v < lo2 or v > hi2)}
posthoc = {}  # post-hoc descriptives added after the preregistered metrics were seen (not part of the verdict)
for s_ in SEASONS:
    P = [r for r in data[s_] if r.get('off') and r['off'].get('plays')]; D = [r for r in data[s_] if r.get('off') and r['off'].get('drives')]
    posthoc[s_] = {'rush_explosive_share': round(sum(r['off']['rush_expl'] for r in P) / sum(r['off']['rush'] for r in P), 4),
                  'dropback_explosive_share': round(sum(r['off']['db_expl'] for r in P) / sum(r['off']['db'] for r in P), 4),
                  'drives_per_game': round(float(np.mean([r['off']['drives'] for r in D])), 3)}
out['posthoc_descriptives'] = posthoc
out['n_notable'] = notable; out['preregistered_verdict'] = 'supported' if notable >= 2 else 'mixed' if notable == 1 else 'contradicted'
(HERE / 'environment.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: out[k] for k in ('metrics', 'n_notable', 'preregistered_verdict')}, indent=1)); print(json.dumps(out['by_season'])); print(json.dumps(out['coverage']))
