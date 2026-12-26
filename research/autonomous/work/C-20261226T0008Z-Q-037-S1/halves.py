"""C-20261226T0008Z-Q-037-S1: are 2026 power-conference margins against non-power FBS opponents built in the second
half? Quarter scores from research/archive/verified/ncaa/ncaa_mfb_linescore_2026.csv.gz joined to research/v8/team-games
2026 by ESPN game id. Regular season; 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261226T0008Z-Q-037-S1/halves.py
"""
import csv, gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
POWER = {'SEC', 'Big Ten', 'Big 12', 'ACC'}; G5 = {'American Athletic', 'Conference USA', 'Mid-American', 'Mountain West', 'Sun Belt'}
ls = defaultdict(lambda: defaultdict(dict))
for r in csv.DictReader(gzip.open(ROOT / 'research/archive/verified/ncaa/ncaa_mfb_linescore_2026.csv.gz', 'rt')):
    if r['season'] != '2026': continue
    per = r['period']; per = int(per) if per.isdigit() else 4 + int(per[:-2] or 1) if per.endswith('OT') else per  # '1OT' -> 5 (fix before any result)
    ls[r['espn_game_id']][r['home_away']][per] = int(r['points']); ls[r['espn_game_id']][r['home_away']]['final'] = int(r['final'])
rows = [r for r in json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
games, drops = [], defaultdict(int)
for r in rows:
    if r['team_conf'] not in POWER or r['opp_conf'] in POWER or 'Notre Dame' in (r['team'], r['opp']): continue
    L = ls.get(str(r['game_id']))
    if not L: drops['no_linescore'] += 1; continue
    sides = {k: v for k, v in L.items()}
    mine = [k for k, v in sides.items() if v.get('final') == r['pf']]; theirs = [k for k, v in sides.items() if v.get('final') == r['pa']]
    if r['pf'] == r['pa'] or len(mine) != 1 or len(theirs) != 1 or mine[0] == theirs[0]: drops['side_match_failed'] += 1; continue
    a, b = sides[mine[0]], sides[theirs[0]]
    if any(sum(v for k, v in s.items() if isinstance(k, int)) != s['final'] for s in (a, b)) or any(q not in s for s in (a, b) for q in (1, 2, 3, 4)):
        drops['quarters_inconsistent'] += 1; continue
    q = [a[i] - b[i] for i in (1, 2, 3, 4)]
    games.append({'gid': r['game_id'], 'week': r['week'], 'opp_g5': r['opp_conf'] in G5, 'q': q, 'H1': q[0] + q[1], 'H2': q[2] + q[3],
                  'ot': sum(a.get(k, 0) - b.get(k, 0) for k in a if isinstance(k, int) and k > 4), 'margin': r['pf'] - r['pa']})
def summ(G, seed=20261226):
    if len(G) < 15: return {'n': len(G), 'note': 'below 15 games'}
    d = np.array([x['H2'] - x['H1'] for x in G]); rng = np.random.default_rng(seed)
    B = [rng.choice(d, len(d)).mean() for _ in range(2000)]
    return {'n': len(G), 'mean_H1': round(float(np.mean([x['H1'] for x in G])), 2), 'mean_H2': round(float(np.mean([x['H2'] for x in G])), 2),
            'D_H2_minus_H1': round(float(d.mean()), 2), 'ci95_D': [round(float(np.percentile(B, p)), 2) for p in (2.5, 97.5)],
            'share_won_second_half': round(float(np.mean([x['H2'] > 0 for x in G])), 3), 'mean_by_quarter': [round(float(np.mean([x['q'][i] for x in G])), 2) for i in range(4)],
            'mean_final_margin': round(float(np.mean([x['margin'] for x in G])), 2)}
prim = summ(games)
if prim['n'] < 15: verdict = 'suspended'
else:
    lo, hi = prim['ci95_D']; verdict = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
out = {'drops': dict(drops), 'primary_all_weeks': prim, 'preregistered_verdict': verdict,
       'secondary': {'weeks_4_14': summ([x for x in games if 4 <= x['week'] <= 14]), 'group_of_five_opponents': summ([x for x in games if x['opp_g5']]),
                     'games_with_overtime': sum(1 for x in games if x['ot'] != 0), 'weeks_present': sorted({x['week'] for x in games})}}
(HERE / 'halves.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
