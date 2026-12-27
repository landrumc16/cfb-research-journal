"""C-20261227T0008Z-Q-041: plays per drive and drive time, 2026 vs 2016-2024 regular seasons (not blind; see
preregistration.md). FBS vs FBS rows with drives; 2025 never opened. Rows with drive_plays > 1.2 x plays (known defect)
are excluded from the drive_plays and drive_secs measures.
Run from the repository root: python3 -I research/autonomous/work/C-20261227T0008Z-Q-041/drives.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
S = list(range(2016, 2025)) + [2026]
def load(s):
    assert s != 2025
    return [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs'] and r.get('off') and r['off'].get('drives')]
clean = lambda r: r['off']['drive_plays'] <= 1.2 * r['off']['plays']
def m(R):
    C = [r for r in R if clean(r)]; f = lambda X, k: sum(r['off'][k] for r in X)
    return {'A_plays_per_drive': f(R, 'plays') / f(R, 'drives'), 'B_drive_plays_per_drive_clean': f(C, 'drive_plays') / f(C, 'drives'),
            'T_secs_per_drive_play_clean': f(C, 'drive_secs') / f(C, 'drive_plays'), 'secs_per_drive_clean': f(C, 'drive_secs') / f(C, 'drives'),
            'drives_per_game': float(np.mean([r['off']['drives'] for r in R])), 'defect_share': 1 - len(C) / len(R)}
D = {s: load(s) for s in S}; V = {s: m(D[s]) for s in S}; ref = S[:-1]
med = float(np.median([V[s]['secs_per_drive_clean'] for s in ref]))
valid_T = all(abs(V[s]['secs_per_drive_clean'] / med - 1) <= 0.15 for s in ref)
G = defaultdict(list)
for r in D[2026]: G[r['game_id']].append(r)
G = list(G.values()); rng = np.random.default_rng(20261227); B = defaultdict(list)
for _ in range(2000):
    for k, v in m([r for i in rng.integers(0, len(G), len(G)) for r in G[i]]).items(): B[k].append(v)
summ = {}
for k in ('A_plays_per_drive', 'B_drive_plays_per_drive_clean', 'T_secs_per_drive_play_clean', 'drives_per_game'):
    vals = [V[s][k] for s in ref]
    summ[k] = {'value_2026': round(V[2026][k], 3), 'ci95_2026': [round(float(np.percentile(B[k], q)), 3) for q in (2.5, 97.5)],
               'min_2016_2024': round(min(vals), 3), 'median_2016_2024': round(float(np.median(vals)), 3), 'max_2016_2024': round(max(vals), 3)}
above = lambda k: V[2026][k] > max(V[s][k] for s in ref); atmed = lambda k: V[2026][k] <= np.median([V[s][k] for s in ref])
A, Bk = 'A_plays_per_drive', 'B_drive_plays_per_drive_clean'
verdict = 'supported' if above(A) and above(Bk) else 'contradicted' if atmed(A) and atmed(Bk) else 'inconclusive'
out = {'by_season': {s: {k: round(v, 3) for k, v in V[s].items()} for s in S}, 'summary_2026_vs_2016_2024': summ,
       'T_validity': {'secs_per_drive_clean_median_2016_2024': round(med, 1), 'valid': valid_T,
                      'ratio_to_median_by_season': {s: round(V[s]['secs_per_drive_clean'] / med, 3) for s in ref}},
       'preregistered_verdict': verdict}
(HERE / 'drives.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: out[k] for k in ('summary_2026_vs_2016_2024', 'T_validity', 'preregistered_verdict')}, indent=1))
