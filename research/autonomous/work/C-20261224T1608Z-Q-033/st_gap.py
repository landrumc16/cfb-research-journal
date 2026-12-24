"""C-20261224T1608Z-Q-033: special-teams per-game contribution, power vs Group of Five, and its share of the
power-side residual against the v8 replay's gaps. Reuses Q-032's season() and Q-029-S1's game matching/calibration
logic. Regular season only; 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1225Z-Q-032/persistence.py'
code = src.read_text().split('\nS = {s: season(s)')[0]; assert 'write_text' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
ST = {s: g['season'](s)[0] for s in range(2016, 2025)}
G5 = {'American Athletic', 'Conference USA', 'Mid-American', 'Mountain West', 'Sun Belt'}
feats = [r for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records'] if 2017 <= r['season'] <= 2024]
tg, conf = {}, {}
for s in range(2016, 2025):
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] == 'regular' and r['team_fbs']:
            conf[(s, r['team'])] = r['team_conf']
            if r['opp_fbs']: tg[(s, str(r['game_id']), r['team'])] = r
power = {}
for r in feats:
    power[(r['season'], r['home'])] = bool(r['home_power']); power[(r['season'], r['away'])] = bool(r['away_power'])
rows = []
for r in feats:
    gp = r['x'].get('gap'); h = tg.get((r['season'], str(r['game_id']), r['home'])); a = tg.get((r['season'], str(r['game_id']), r['away']))
    if gp is None or not h or not a: continue
    rows.append({'s': r['season'], 'w': r['week'], 'gap': gp, 'margin': h['pf'] - h['pa'], 'home': r['home'], 'away': r['away'],
                 'hc': h['team_conf'], 'ac': a['team_conf'], 'hp': bool(r['home_power']), 'ap': bool(r['away_power'])})
def calib(rs):
    X = np.c_[np.ones(len(rs)), [r['gap'] for r in rs]]; y = np.array([r['margin'] for r in rs], float)
    return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
def select(rs, g5_only=True):
    out = []
    for i, r in enumerate(rs):
        if not (4 <= r['w'] <= 14) or r['hc'] == r['ac'] or r['hp'] == r['ap']: continue
        sg = 1 if r['hp'] else -1; P, O = (r['home'], r['away']) if sg == 1 else (r['away'], r['home']); oc = r['ac'] if sg == 1 else r['hc']
        if g5_only and oc not in G5: continue
        s = r['s']; cur = ST[s].get(P), ST[s].get(O); prev = ST.get(s - 1, {}).get(P), ST.get(s - 1, {}).get(O)
        if None in cur: continue
        stv = lambda d: d['fg_poe'] + d['ret_td']
        out.append((i, sg, stv(cur[0]) - stv(cur[1]), None if None in prev else stv(prev[0]) - stv(prev[1])))
    return out
def stats(rs, g5_only=True):
    e = calib(rs); sel = select(rs, g5_only)
    res = np.array([sg * e[i] for i, sg, _, _ in sel]); d = np.array([x for _, _, x, _ in sel])
    A = float(d.mean()); M = float(res.mean())
    b = np.linalg.lstsq(np.c_[np.ones(len(d)), d], res, rcond=None)[0]
    pv = [(sg * e[i], p) for i, sg, _, p in sel if p is not None]
    bp = np.linalg.lstsq(np.c_[np.ones(len(pv)), [p for _, p in pv]], np.array([x for x, _ in pv]), rcond=None)[0] if len(pv) > 5 else [None, None]
    return {'n_games': len(sel), 'A_mean_st_diff': A, 'M_mean_residual': M, 'M_adjusted_intercept': float(b[0]), 'slope_resid_on_st': float(b[1]),
            'n_prev': len(pv), 'M_adjusted_prev_season_st': None if bp[0] is None else float(bp[0]), 'mean_prev_st_diff': float(np.mean([p for _, p in pv])) if pv else None}
by_season = defaultdict(list)
for r in rows: by_season[r['s']].append(r)
seasons = sorted(by_season)
def boot(g5_only=True):
    rng = np.random.default_rng(20261224); B = defaultdict(list)
    for _ in range(2000):
        rs = [r for k in rng.integers(0, len(seasons), len(seasons)) for r in by_season[seasons[k]]]
        st = stats(rs, g5_only)
        for k in ('A_mean_st_diff', 'M_mean_residual', 'M_adjusted_intercept', 'M_adjusted_prev_season_st'):
            if st[k] is not None: B[k].append(st[k])
    return {k: [round(float(np.percentile(v, 2.5)), 2), round(float(np.percentile(v, 97.5)), 2)] for k, v in B.items()}
rd = lambda d: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}
prim = rd(stats(rows)) | {'ci95': boot()}
lo, hi = prim['ci95']['A_mean_st_diff']
verdict = 'supported' if lo > 1.0 else 'contradicted' if hi < 1.0 else 'inconclusive'
grp = defaultdict(list)
for s in range(2016, 2025):
    for t, d in ST[s].items():
        c = conf.get((s, t)); p = power.get((s, t))
        key = 'power' if p else ('group_of_five' if c in G5 else 'other_nonpower')
        if p is None and c not in G5: key = 'unflagged'
        grp[key].append(d['fg_poe'] + d['ret_td'])
part1 = {k: {'team_seasons': len(v), 'mean_st_per_game': round(float(np.mean(v)), 3)} for k, v in sorted(grp.items())}
out = {'part1_team_season_means': part1,
       'part1_power_minus_g5': round(part1['power']['mean_st_per_game'] - part1['group_of_five']['mean_st_per_game'], 3),
       'part2_primary_g5_weeks_4_14': prim, 'preregistered_verdict': verdict,
       'secondary_all_nonpower': rd(stats(rows, False)) | {'ci95': boot(False)}}
(HERE / 'st_gap.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
