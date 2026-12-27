"""C-20261227T1608Z-Q-042: did 2026 teams off a bye beat the archived production forecast margin? Evaluation of
preserved forecasts only. data/pregame-2026-history.json matched to research/v8/team-games/2026 regular-season FBS-vs-FBS
games by game id. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261227T1608Z-Q-042/bye_forecasts.py
"""
import gzip, json
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
F = json.load(open(ROOT / 'data/pregame-2026-history.json'))
# Alias fix added after the first run reported 10 name mismatches (same four aliases as the review of C-20261225T0008Z-Q-035); applied before any residual was printed.
ALIAS = {'Appalachian State': 'App State', 'Miami (FL)': 'Miami', 'ULM': 'UL Monroe', 'Sam Houston State': 'Sam Houston'}
for f in F.values(): f['home'] = ALIAS.get(f['home'], f['home']); f['away'] = ALIAS.get(f['away'], f['away'])
rows = [r for r in json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows'] if r['season_type'] == 'regular']
pd = lambda x: datetime.fromisoformat(x.replace('Z', '+00:00'))
sched = defaultdict(list)
for r in rows:
    if r['team_fbs']: sched[r['team']].append((pd(r['date']), str(r['game_id'])))
rest = {}
for t, L in sched.items():
    L.sort()
    for (d0, _), (d1, gid) in zip(L, L[1:]): rest[(gid, t)] = round((d1 - d0).total_seconds() / 86400)
cat = lambda d: None if d is None else 'short' if d < 6 else 'bye' if d >= 13 else 'normal'
home_rows = {str(r['game_id']): r for r in rows if r['team_fbs'] and r['opp_fbs'] and (r['site'] == 'home' or (r['site'] == 'neutral' and r['team'] < r['opp']))}
drops = defaultdict(int); games = []
for gid, f in F.items():
    r = home_rows.get(str(gid))
    if r is None: drops['not_regular_fbs_vs_fbs'] += 1; continue
    if r['team'] != f['home']:
        if r['opp'] == f['home']: drops['home_orientation_mismatch_flipped'] += 1; sign = -1
        else: drops['team_name_mismatch'] += 1; continue
    else: sign = 1
    rec, gd = pd(f['forecast_recorded_at']), pd(r['date'])
    if rec >= gd: drops['recorded_after_kickoff'] += 1; continue
    actual = sign * (r['pf'] - r['pa'])
    rh, ra = (rest.get((str(gid), r['team'])), rest.get((str(gid), r['opp'])))
    if sign == -1: rh, ra = ra, rh
    games.append({'gid': gid, 'week': f['week'], 'e': actual - f['home_margin'], 'fm': f['home_margin'], 'am': actual, 'ch': cat(rh), 'ca': cat(ra), 'lead_h': (gd - rec).total_seconds() / 3600})
def side(G):
    out = []
    for x in G:
        if {x['ch'], x['ca']} == {'bye', 'normal'}:
            s = 1 if x['ch'] == 'bye' else -1; out.append((s * x['e'], s * x['fm'], s * x['am']))
    return np.array(out) if out else np.zeros((0, 3))
def summ(G, seed=20261227):
    A = side(G)
    if len(A) < 30: return {'n': len(A), 'note': 'below 30'}
    rng = np.random.default_rng(seed); B = [A[rng.integers(0, len(A), len(A)), 0].mean() for _ in range(2000)]
    return {'n': len(A), 'D_mean_bye_side_residual': round(float(A[:, 0].mean()), 2), 'ci95': [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)],
            'bye_side_mean_forecast_margin': round(float(A[:, 1].mean()), 2), 'bye_side_mean_actual_margin': round(float(A[:, 2].mean()), 2)}
prim = summ(games)
verdict = 'suspended' if prim['n'] < 30 else ('supported' if prim['ci95'][0] > 0 else 'contradicted' if prim['ci95'][1] < 0 else 'inconclusive')
nn = [x['e'] for x in games if x['ch'] == 'normal' and x['ca'] == 'normal']
out = {'forecasts': len(F), 'matched_games': len(games), 'drops': dict(drops), 'weeks': sorted({x['week'] for x in games}),
       'category_pairs': {k: v for k, v in sorted(defaultdict(int, {('+'.join(sorted([str(x['ch']), str(x['ca'])]))): sum(1 for y in games if sorted([str(y['ch']), str(y['ca'])]) == sorted([str(x['ch']), str(x['ca'])])) for x in games}).items())},
       'primary': prim, 'preregistered_verdict': verdict,
       'secondary': {'normal_vs_normal_mean_home_residual': {'n': len(nn), 'mean': round(float(np.mean(nn)), 2) if nn else None},
                     'recorded_24h_or_more_before': summ([x for x in games if x['lead_h'] >= 24])}}
(HERE / 'bye_forecasts.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
