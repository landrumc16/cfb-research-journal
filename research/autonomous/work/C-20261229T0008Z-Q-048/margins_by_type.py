"""C-20261229T0008Z-Q-048: spread of FBS-vs-FBS game margins by game type (conference vs non-conference), regular
seasons 2016-2024 and 2026. 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261229T0008Z-Q-048/margins_by_type.py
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
            conf = int(r['team_conf'] == r['opp_conf'] and r['team_conf'] != 'FBS Independents')
            out.append((conf, r['pf'] - r['pa']))
    return out
G = {s: games(s) for s in S}; out = {'by_season': {}}
for s in S:
    d = {}
    for k, name in ((1, 'conference'), (0, 'non_conference')):
        m = np.array([x for c, x in G[s] if c == k])
        d[name] = {'games': len(m), 'sd_margin': round(float(np.std(m, ddof=1)), 3), 'mean_abs_margin': round(float(np.mean(np.abs(m))), 3)}
    out['by_season'][s] = d
narrow = {}; rng = np.random.default_rng(20261229)
for name, k in (('conference', 1), ('non_conference', 0)):
    ref = [out['by_season'][s][name]['sd_margin'] for s in S[:-1]]; v = out['by_season'][2026][name]['sd_margin']
    m = np.array([x for c, x in G[2026] if c == k]); B = [np.std(m[rng.integers(0, len(m), len(m))], ddof=1) for _ in range(2000)]
    narrow[name] = {'sd_2026': v, 'ci95_2026': [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)], 'range_2016_2024': [min(ref), max(ref)], 'narrow': bool(v < min(ref))}
c, n = narrow['conference']['narrow'], narrow['non_conference']['narrow']
out |= {'narrow_test': narrow, 'preregistered_verdict': 'supported' if c and not n else 'contradicted' if n and not c else 'mixed' if c and n else 'inconclusive'}
(HERE / 'margins_by_type.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
