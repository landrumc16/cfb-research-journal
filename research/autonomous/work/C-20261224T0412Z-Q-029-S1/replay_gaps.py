"""C-20261224T0412Z-Q-029-S1: do cross-conference games show Q-029's conference pattern (power beating the gap, Group of
Five falling short) on the v8 incumbent-method replay's own pregame gaps? Preregistered in preregistration.md.
2017-2024 regular season; 2025 never loaded; postseason not used.
Run from repo root: python3 -I research/autonomous/work/C-20261224T0412Z-Q-029-S1/replay_gaps.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = range(2017, 2025)
feats = [r for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records'] if r['season'] in SEASONS]
tg = {}
for s in SEASONS:
    assert s != 2025
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']: tg[(s, str(r['game_id']), r['team'])] = r
rows, drop = [], defaultdict(int)
for r in feats:
    g = r['x'].get('gap'); h = tg.get((r['season'], str(r['game_id']), r['home'])); a = tg.get((r['season'], str(r['game_id']), r['away']))
    if g is None: drop['no_gap'] += 1; continue
    if not h or not a: drop['not_regular_fbs_fbs'] += 1; continue
    rows.append({'s': r['season'], 'w': r['week'], 'gap': g, 'margin': h['pf'] - h['pa'], 'hc': h['team_conf'], 'ac': a['team_conf'],
                 'hp': bool(r['home_power']), 'ap': bool(r['away_power']), 'check_margin': r['margin'] == h['pf'] - h['pa']})
def resid(rs):
    X = np.c_[np.ones(len(rs)), [r['gap'] for r in rs]]; b = np.linalg.lstsq(X, np.array([r['margin'] for r in rs], float), rcond=None)[0]
    return b, np.array([r['margin'] for r in rs]) - X @ b
b, e = resid(rows)
for r, v in zip(rows, e): r['res'] = float(v)
def pg(rs, lo, hi, skip=()):  # power-vs-G5 cross-conference games, residual from the power side
    out = []
    for i, r in enumerate(rs):
        if not (lo <= r['w'] <= hi) or r['s'] in skip or r['hc'] == r['ac'] or r['hp'] == r['ap']: continue
        out.append((i, 1 if r['hp'] else -1))
    return out
def M(rs, res, sel): return float(np.mean([sg * res[i] for i, sg in sel])) if sel else None
def boot(sel_args):
    rng = np.random.default_rng(20261224); B = []; n = len(rows)
    for _ in range(2000):
        idx = rng.integers(0, n, n); rs = [rows[i] for i in idx]; _, res = resid(rs); sel = pg(rs, *sel_args)
        if sel: B.append(M(rs, res, sel))
    return [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)]
def block(lo, hi, skip=()):
    sel = pg(rows, lo, hi, skip)
    return {'n_games': len(sel), 'M': None if not sel else round(M(rows, e, sel), 2), 'ci95': boot((lo, hi, skip)) if sel else None,
            'power_win_rate': None if not sel else round(float(np.mean([(sg * rows[i]['margin']) > 0 for i, sg in sel])), 3),
            'mean_power_side_gap': None if not sel else round(float(np.mean([sg * rows[i]['gap'] for i, sg in sel])), 2)}
prim = block(4, 6)
if prim['n_games'] < 30: verdict = 'suspended'
else:
    lo, hi = prim['ci95']; verdict = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
conf = defaultdict(list)
for r in rows:
    if 4 <= r['w'] <= 14 and r['hc'] != r['ac']:
        conf[r['hc']].append(r['res']); conf[r['ac']].append(-r['res'])
q029 = json.load(open(ROOT / 'research/autonomous/work/C-20261220T0009Z-Q-029/conference_exposure.json'))['descriptive']['per_conference_mean_residual']
cm = {k: {'n': len(v), 'mean_res': round(float(np.mean(v)), 2)} for k, v in sorted(conf.items())}
common = [k for k in q029 if k in cm]
out = {'n_rows': len(rows), 'drops': dict(drop), 'margin_matches_record': sum(r['check_margin'] for r in rows),
       'calibration': {'a': round(float(b[0]), 3), 'b': round(float(b[1]), 3), 'resid_sd': round(float(np.std(e)), 2)},
       'primary_weeks_4_6': prim, 'preregistered_verdict': verdict,
       'secondary': {'a_weeks_4_14': block(4, 14), 'c_weeks_4_6_without_2020': block(4, 6, (2020,)),
                     'b_conference_means_weeks_4_14': cm,
                     'b_corr_with_Q029_descriptive': {'conferences': common, 'r': round(float(np.corrcoef([q029[k] for k in common], [cm[k]['mean_res'] for k in common])[0, 1]), 3)},
                     'primary_games_by_season': {s: len([1 for i, _ in pg(rows, 4, 6) if rows[i]['s'] == s]) for s in SEASONS}}}
(HERE / 'replay_gaps.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
