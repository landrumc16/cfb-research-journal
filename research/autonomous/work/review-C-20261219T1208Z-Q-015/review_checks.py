"""Independent review checks for C-20261219T1208Z-Q-015 (not part of the finding).
 1. Noise-corrected (disattenuated) split-half correlations: r / (1 - binomial noise share), for red-zone TD rate
    (noise on trips) and success rate (noise on plays), offense, first/second-half split as in the finding.
 2. Alternate-game split (odd vs even games by date): observed r for both measures and their difference.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261219T1208Z-Q-015/review_checks.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261219T1208Z-Q-015/red_zone.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def halves(s, alt):
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if m.ok(r)]
    D = defaultdict(list)
    for r in rows: D[m.canon(r['team'])].append((r['date'], r['off']))
    agg = lambda gs: {'rz': sum(o.get('rz_td') or 0 for _, o in gs) / max(1, sum(o.get('rz_trips') or 0 for _, o in gs)),
                      'trips': sum(o.get('rz_trips') or 0 for _, o in gs), 'sr': sum(o['succ'] for _, o in gs) / sum(o['plays'] for _, o in gs),
                      'plays': sum(o['plays'] for _, o in gs)}
    out = []
    for t, g in D.items():
        g.sort(key=lambda x: x[0]); k = len(g) // 2
        GA, GB = (g[0::2], g[1::2]) if alt else (g[:k], g[k:])
        A, B = agg(GA), agg(GB)
        if len(GA) >= 4 and len(GB) >= 4 and A['trips'] >= 5 and B['trips'] >= 5: out.append((A, B))
    return out
res = {}
for name, alt in (('first_second_half', False), ('alternate_games', True)):
    pr = [p for s in m.SEASONS for p in halves(s, alt)]
    def stats(key, nkey):
        x = np.array([a[key] for a, _ in pr]); y = np.array([b[key] for _, b in pr])
        allv = np.r_[x, y]; n = np.r_[[a[nkey] for a, _ in pr], [b[nkey] for _, b in pr]]
        noise = float(np.mean(allv * (1 - allv) / n)); var = float(np.var(allv, ddof=1)); r = float(np.corrcoef(x, y)[0, 1])
        return {'r': round(r, 3), 'noise_share': round(noise / var, 3), 'r_noise_corrected': round(r / (1 - noise / var), 3)}
    res[name] = {'team_seasons': len(pr), 'red_zone_td_rate': stats('rz', 'trips'), 'success_rate': stats('sr', 'plays')}
(HERE / 'review_checks.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
