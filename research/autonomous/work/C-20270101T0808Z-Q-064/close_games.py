"""C-20270101T0808Z-Q-064: share of FBS-vs-FBS regular-season games (weeks 1-14) decided by 8 or fewer and by 3 or
fewer points, 2016-2024 and 2026, with a scoring-scaled threshold as a secondary. 2025 never opened. Preregistered.
Run from the repository root: python3 -I research/autonomous/work/C-20270101T0808Z-Q-064/close_games.py
"""
import gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
S = list(range(2016, 2025)) + [2026]
def season(s):
    assert s != 2025
    M, P = [], []
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] != 'regular' or not (r['team_fbs'] and r['opp_fbs']) or not (1 <= r['week'] <= 14): continue
        P.append(r['pf'])
        if r['site'] == 'home' or (r['site'] == 'neutral' and r['team'] < r['opp']): M.append(abs(r['pf'] - r['pa']))
    return np.array(M), float(np.mean(P))
D = {s: season(s) for s in S}
ppg_ref = float(np.mean([D[s][1] for s in S[:-1]]))
out = {'by_season': {}, 'ppg_mean_2016_2024': round(ppg_ref, 3)}
for s in S:
    m, ppg = D[s]; thr = 8 * ppg / ppg_ref
    out['by_season'][s] = {'games': len(m), 'share_le8': round(float((m <= 8).mean()), 4), 'share_le3': round(float((m <= 3).mean()), 4),
                           'points_per_team_game': round(ppg, 3), 'scaled_threshold': round(thr, 3), 'share_le_scaled': round(float((m <= thr).mean()), 4)}
m26 = D[2026][0]; rng = np.random.default_rng(20270101)
B = [float((m26[rng.integers(0, len(m26), len(m26))] <= 8).mean()) for _ in range(2000)]
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
mx = max(out['by_season'][s]['share_le8'] for s in S[:-1]); v = out['by_season'][2026]['share_le8']
out |= {'share_le8_2026': v, 'ci95_2026': ci, 'max_2016_2024': mx, 'range_2016_2024': [min(out['by_season'][s]['share_le8'] for s in S[:-1]), mx],
        'preregistered_verdict': 'supported' if ci[0] > mx else 'contradicted' if v <= mx else 'inconclusive'}
(HERE / 'close_games.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, out['by_season'][s])
