"""Independent review of C-20261216T1610Z-Q-023 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261216T1610Z-Q-023/provenance.py
Data-provenance check only (no fitting, no outcome analysis). For 2024, compares each FBS team's offensive play total in
data/knowledge/acquired/advanced_stats-2024.json (from /stats/season/advanced, year= only) with the sum of its
REGULAR-season offensive plays in research/v8/team-games/2024.json.gz. Teams are split by whether a postseason row exists
for them (only its existence is read; no postseason statistic or result is read). If the season file includes
postseason games, the excess over regular-season plays should be larger for teams that played a postseason game.
Also tallies receipt query shapes by endpoint.
"""
import collections, gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
canon = lambda t: ALIAS.get(t, t)
rows = json.load(gzip.open(ROOT / 'research/v8/team-games/2024.json.gz'))['rows']
reg = collections.defaultdict(int); post = set(); reg_all = collections.defaultdict(bool)
for r in rows:
    if r.get('season_type') == 'regular':
        if r.get('has_plays') and r.get('off'):
            reg[canon(r['team'])] += r['off'].get('plays') or 0
        else:
            reg_all[canon(r['team'])] = True  # a regular-season game without plays: exclude team
    elif r.get('season_type') == 'postseason':
        post.add(canon(r['team']))
adv = json.load(open(ROOT / 'data/knowledge/acquired/advanced_stats-2024.json'))['data']
adv = adv if isinstance(adv, dict) else {a.get('team'): a for a in adv}
res = {'post': [], 'none': []}
for t, a in adv.items():
    t = canon(t)
    if t in reg and not reg_all[t] and isinstance((a.get('offense') or {}).get('plays'), (int, float)):
        res['post' if t in post else 'none'].append(a['offense']['plays'] - reg[t])
rc = json.load(open(ROOT / 'data/knowledge/acquired/receipt.json'))
shapes = collections.Counter((c['endpoint'], c['query'].replace(str(c.get('season')), 'Y')) for c in rc['calls'])
out = {'note': 'provenance check; 2024 only; no postseason statistic read',
       'teams_with_postseason_game': {'n': len(res['post']), 'median_excess_plays': float(np.median(res['post'])), 'mean_excess_plays': round(float(np.mean(res['post'])), 1)},
       'teams_without': {'n': len(res['none']), 'median_excess_plays': float(np.median(res['none'])), 'mean_excess_plays': round(float(np.mean(res['none'])), 1)},
       'receipt_query_shapes': {f'{e} {q}': n for (e, q), n in sorted(shapes.items())}}
(HERE / 'provenance.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
