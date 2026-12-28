"""C-20261228T2012Z-Q-047: model-free FBS upset rate by season-to-date scoring margin, weeks 5-14, regular season
2016-2024 and 2026. Preregistered in preregistration.md. 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261228T2012Z-Q-047/upsets.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
S = list(range(2016, 2025)) + [2026]
def season(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
    hist = defaultdict(list)
    for r in rows: hist[r['team']].append((r['week'], r['pf'] - r['pa']))
    seen, out = set(), []
    for r in rows:
        gid = str(r['game_id'])
        if gid in seen or not (5 <= r['week'] <= 14) or r['pf'] == r['pa']: continue
        seen.add(gid)
        a = [m for w, m in hist[r['team']] if w < r['week']]; b = [m for w, m in hist[r['opp']] if w < r['week']]
        if len(a) < 2 or len(b) < 2: continue
        ma, mb = np.mean(a), np.mean(b)
        if ma == mb: continue
        lower_is_team = ma < mb; team_won = r['pf'] > r['pa']
        site = r['site'] if lower_is_team else {'home': 'away', 'away': 'home'}.get(r['site'], 'neutral')
        out.append({'w': r['week'], 'upset': int(team_won == lower_is_team), 'gap': abs(ma - mb), 'lower_site': site})
    return out
D = {s: season(s) for s in S}
U = lambda G: float(np.mean([x['upset'] for x in G])) if G else None
by = {s: {'games': len(D[s]), 'upset_rate': round(U(D[s]), 4),
          'by_lower_team_site': {k: {'n': sum(x['lower_site'] == k for x in D[s]), 'U': round(U([x for x in D[s] if x['lower_site'] == k]), 3) if any(x['lower_site'] == k for x in D[s]) else None} for k in ('home', 'away', 'neutral')},
          'gap_10_plus': {'n': sum(x['gap'] >= 10 for x in D[s]), 'U': round(U([x for x in D[s] if x['gap'] >= 10]), 3)},
          'weeks_5_9': round(U([x for x in D[s] if x['w'] <= 9]), 3), 'weeks_10_14': round(U([x for x in D[s] if x['w'] >= 10]), 3)} for s in S}
bl = defaultdict(list)
for x in D[2026]: bl[x['w']].append(x)
bl = list(bl.values()); rng = np.random.default_rng(20261228)
B = [U([x for k in rng.integers(0, len(bl), len(bl)) for x in bl[k]]) for _ in range(2000)]
ci = [round(float(np.percentile(B, 2.5)), 4), round(float(np.percentile(B, 97.5)), 4)]
ref = [by[s]['upset_rate'] for s in S[:-1]]; lo, hi = min(ref), max(ref); v = by[2026]['upset_rate']
out = {'by_season': by, 'upset_rate_2026': v, 'ci95_2026': ci, 'range_2016_2024': [lo, hi], 'mean_2016_2024': round(float(np.mean(ref)), 4),
       'preregistered_verdict': 'supported' if ci[0] > hi else 'contradicted' if v <= hi else 'inconclusive'}
(HERE / 'upsets.json').write_text(json.dumps(out, indent=1, default=int) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1, default=int))
for s in S: print(s, by[s]['games'], by[s]['upset_rate'], by[s]['gap_10_plus'], by[s]['weeks_5_9'], by[s]['weeks_10_14'], by[s]['by_lower_team_site']['home']['U'], by[s]['by_lower_team_site']['away']['U'])
