"""C-20261228T0808Z-Q-045-S1: spread of FBS team strength (SD of ridge ratings, penalty 0.01) per regular season
2016-2024 and 2026, against the 2026 drop in the spread of margins. Reuses games() and ridge() from
C-20261223T1608Z-Q-025-S1/replay.py. 2025 never loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261228T0808Z-Q-045-S1/strength_spread.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert '.write_text(' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]
def fit(G, lam):
    r, h = ridge(G, {}, lam); sd = float(np.std(list(r.values()), ddof=1))
    res = [x['margin'] - (h * x['hfa'] + r[x['home']] - r[x['away']]) for x in G]
    return sd, float(np.std(res, ddof=1)), float(h)
out = {'by_season': {}}
for s in S:
    G = games(s); sd, rs, h = fit(G, 0.01); sd1, _, _ = fit(G, 1.0)
    out['by_season'][s] = {'games': len(G), 'rating_sd_pen001': round(sd, 3), 'rating_sd_pen1': round(sd1, 3), 'resid_sd': round(rs, 3), 'home_edge': round(h, 2)}
# league points per FBS-vs-FBS team-game, from the same game rows (home and away points)
import gzip
for s in S:
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
    ppg = float(np.mean([r['pf'] for r in rows])); v = out['by_season'][s]
    v['points_per_team_game'] = round(ppg, 3); v['relative_rating_sd'] = round(v['rating_sd_pen001'] / ppg, 4)
G = games(2026); rng = np.random.default_rng(20261228); B = []
for _ in range(2000):
    B.append(fit([G[i] for i in rng.integers(0, len(G), len(G))], 0.01)[0])
ci = [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
ref = [out['by_season'][s]['rating_sd_pen001'] for s in S[:-1]]; lo, hi = min(ref), max(ref); v = out['by_season'][2026]['rating_sd_pen001']
verdict = 'supported' if ci[1] < lo else 'contradicted' if lo <= v <= hi else 'inconclusive'
out |= {'ci95_rating_sd_2026': ci, 'range_rating_sd_2016_2024': [lo, hi], 'preregistered_verdict': verdict,
        'note': 'bootstrap resamples games with replacement, which adds estimation noise to ratings; the CI is indicative'}
(HERE / 'strength_spread.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
