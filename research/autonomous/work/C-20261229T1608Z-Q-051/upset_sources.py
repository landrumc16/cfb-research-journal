"""C-20261229T1608Z-Q-051: where 2026's extra upsets in 10+ point mismatches came from (favourite site, week band,
favourite rest), against pooled 2016-2024. Reuses C-20261228T2012Z-Q-047/upsets.py season(), patched only to keep the
game id and favourite. Public research/v8 inputs only; 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261229T1608Z-Q-051/upset_sources.py
"""
import gzip, json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T2012Z-Q-047/upsets.py'
code = src.read_text().split('\nD = {s: season(s) for s in S}')[0]
old = "out.append({'w': r['week'], 'upset': int(team_won == lower_is_team), 'gap': abs(ma - mb), 'lower_site': site})"
assert old in code
code = code.replace(old, "out.append({'w': r['week'], 'upset': int(team_won == lower_is_team), 'gap': abs(ma - mb), 'lower_site': site, 'gid': gid, 'fav': (r['opp'] if lower_is_team else r['team'])})", 1)
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
S, season = g['S'], g['season']
def rest(s):
    sched = defaultdict(list)
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] == 'regular' and r['team_fbs']: sched[r['team']].append((datetime.fromisoformat(r['date'].replace('Z', '+00:00')), str(r['game_id'])))
    out = {}
    for t, L in sched.items():
        L.sort()
        for (d0, _), (d1, gid) in zip(L, L[1:]): out[(gid, t)] = round((d1 - d0).total_seconds() / 86400)
    return out
recs = {}
for s in S:
    R = rest(s); G = []
    for x in season(s):
        if x['gap'] < 10: continue
        d = R.get((x['gid'], x['fav'])); x['fav_rest'] = None if d is None else ('short_or_bye' if d < 6 or d >= 13 else 'normal')
        G.append(x)
    recs[s] = G
late, pooled = recs[2026], [x for s in S[:-1] for x in recs[s]]
groups = {'fav_road': lambda x: x['lower_site'] == 'home', 'fav_home': lambda x: x['lower_site'] == 'away',
          'weeks_5_9': lambda x: x['w'] <= 9, 'weeks_10_14': lambda x: x['w'] >= 10,
          'fav_short_or_bye': lambda x: x['fav_rest'] == 'short_or_bye', 'fav_normal_rest': lambda x: x['fav_rest'] == 'normal'}
U = lambda G: float(np.mean([x['upset'] for x in G])) if G else float('nan')
a26, ap = np.array(late, dtype=object), np.array(pooled, dtype=object)
rng = np.random.default_rng(20261229); B = defaultdict(list)
for _ in range(2000):
    L = list(a26[rng.integers(0, len(a26), len(a26))]); P = list(ap[rng.integers(0, len(ap), len(ap))])
    ex = {k: U([x for x in L if f(x)]) - U([x for x in P if f(x)]) for k, f in groups.items()}
    for k, v in ex.items(): B[k].append(v)
    B['DiD'].append(ex['fav_road'] - ex['fav_home'])
ci = lambda v: [round(float(np.nanpercentile(v, 2.5)), 3), round(float(np.nanpercentile(v, 97.5)), 3)]
sub = {k: {'n_2026': sum(1 for x in late if f(x)), 'U_2026': round(U([x for x in late if f(x)]), 3), 'n_pooled': sum(1 for x in pooled if f(x)),
           'U_pooled': round(U([x for x in pooled if f(x)]), 3), 'excess': round(U([x for x in late if f(x)]) - U([x for x in pooled if f(x)]), 3), 'ci95_excess': ci(B[k])} for k, f in groups.items()}
did = sub['fav_road']['excess'] - sub['fav_home']['excess']; lo, hi = ci(B['DiD'])
out = {'n_2026': len(late), 'n_pooled_2016_2024': len(pooled), 'overall_U_2026': round(U(late), 3), 'overall_U_pooled': round(U(pooled), 3),
       'subgroups': sub, 'DiD_road_minus_home': round(did, 3), 'ci95_DiD': [lo, hi],
       'preregistered_verdict': 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'}
(HERE / 'upset_sources.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
