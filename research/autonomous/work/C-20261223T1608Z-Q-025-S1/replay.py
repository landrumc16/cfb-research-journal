"""C-20261223T1608Z-Q-025-S1: independent season-to-date margin-rating replay (NOT the production model).
Preregistered in preregistration.md (same folder): ridge ratings, prior 0.6 x previous final, penalty 3 toward prior,
p = Phi(m/16); Brier and calibration slope, weeks 1-4 vs 5-14. Regular season, FBS vs FBS; 2025 never loaded.
Run from the repository root: python3 -I research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py
"""
import gzip, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = list(range(2016, 2025)) + [2026]
def games(s):
    if s == 2015:
        d = json.load(open(ROOT / 'data/knowledge/acquired/games-2015.json'))['data']
        return [{'week': g['week'], 'home': g['home'], 'away': g['away'], 'hfa': 0 if g['neutral_site'] else 1,
                 'margin': g['home_score'] - g['away_score']} for g in d
                if g['season_type'] == 'regular' and g.get('completed') and g['home_division'] == 'fbs' and g['away_division'] == 'fbs']
    assert s != 2025
    out = []
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] != 'regular' or not (r['team_fbs'] and r['opp_fbs']): continue
        if r['site'] == 'home' or (r['site'] == 'neutral' and r['team'] < r['opp']):
            out.append({'week': r['week'], 'home': r['team'], 'away': r['opp'], 'hfa': int(r['site'] == 'home'), 'margin': r['pf'] - r['pa']})
    return out
def ridge(gs, prior, lam, h_fixed=None):
    teams = sorted({g['home'] for g in gs} | {g['away'] for g in gs} | set(prior))
    if not teams: return {}, (2.5 if h_fixed is None else h_fixed)  # 2026 week 1: no games, no prior
    ix = {t: i for i, t in enumerate(teams)}; n = len(teams)
    rows, y = [], []
    for g in gs:
        x = np.zeros(n + 1); x[ix[g['home']]] = 1; x[ix[g['away']]] = -1; x[n] = g['hfa']; rows.append(x); y.append(g['margin'])
    for t in teams:
        x = np.zeros(n + 1); x[ix[t]] = math.sqrt(lam); rows.append(x); y.append(math.sqrt(lam) * prior.get(t, 0.0))
    X, Y = np.array(rows), np.array(y)
    if h_fixed is not None or not any(g['hfa'] for g in gs):
        h = 2.5 if h_fixed is None else h_fixed; Y = Y - X[:, n] * h; b = np.linalg.lstsq(X[:, :n], Y, rcond=None)[0]
        return {t: b[ix[t]] for t in teams}, h
    b = np.linalg.lstsq(X, Y, rcond=None)[0]
    return {t: b[ix[t]] for t in teams}, b[n]
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
preds, coverage = [], {}
for s in SEASONS:
    G = games(s)
    prior = {} if s == 2026 else {t: 0.6 * v for t, v in ridge(games(s - 1), {}, 1.0)[0].items()}
    cur = {g['home'] for g in G} | {g['away'] for g in G}
    coverage[s] = {'games': len(G), 'teams': len(cur), 'teams_with_prior': len(cur & set(prior))}
    for w in sorted({g['week'] for g in G}):
        if w > 14: continue
        past = [g for g in G if g['week'] < w]
        r, h = ridge(past, prior, 3.0, h_fixed=2.5 if not past else None)
        for g in (g for g in G if g['week'] == w):
            m = h * g['hfa'] + r.get(g['home'], prior.get(g['home'], 0)) - r.get(g['away'], prior.get(g['away'], 0))
            if g['margin'] == 0: continue
            preds.append({'season': s, 'week': w, 'p': Phi(m / 16), 'y': int(g['margin'] > 0), 'm': m, 'margin': g['margin']})
def brier(ps): return float(np.mean([(q['p'] - q['y']) ** 2 for q in ps]))
def slope(ps):
    x = np.array([math.log(min(max(q['p'], 1e-6), 1 - 1e-6) / (1 - min(max(q['p'], 1e-6), 1 - 1e-6))) for q in ps]); y = np.array([q['y'] for q in ps], float)
    b = np.zeros(2); X = np.c_[np.ones(len(x)), x]
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p); b = b + np.linalg.solve(X.T @ (X * W[:, None]), X.T @ (y - p))
    return float(b[1])
def blocks(ps):
    d = defaultdict(list)
    for q in ps: d[(q['season'], q['week'])].append(q)
    return list(d.values())
def analyse(ps, tag):
    early = [q for q in ps if q['week'] <= 4]; late = [q for q in ps if 5 <= q['week'] <= 14]
    be, bl = blocks(early), blocks(late); rng = np.random.default_rng(20261223); dB, se, sl = [], [], []
    for _ in range(2000):
        e = [q for i in rng.integers(0, len(be), len(be)) for q in be[i]]; l = [q for i in rng.integers(0, len(bl), len(bl)) for q in bl[i]]
        dB.append(brier(e) - brier(l)); se.append(slope(e)); sl.append(slope(l))
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    per = lambda P: {'games': len(P), 'brier': round(brier(P), 4), 'brier_const_0_5': 0.25,
                     'skill_vs_0_5': round(1 - brier(P) / 0.25, 3), 'mean_abs_pred_margin': round(float(np.mean([abs(q['m']) for q in P])), 1),
                     'mean_abs_margin': round(float(np.mean([abs(q['margin']) for q in P])), 1), 'home_win_rate': round(float(np.mean([q['y'] for q in P])), 3)}
    out = {'weeks_1_4': per(early) | {'calibration_slope': round(slope(early), 3), 'ci95_slope': ci(se)},
           'weeks_5_14': per(late) | {'calibration_slope': round(slope(late), 3), 'ci95_slope': ci(sl)},
           'dB_early_minus_late': round(brier(early) - brier(late), 4), 'ci95_dB': ci(dB),
           'per_week_brier': {w: round(brier([q for q in ps if q['week'] == w]), 4) for w in range(1, 15) if any(q['week'] == w for q in ps)}}
    if tag == 'primary':
        lo, hi = out['ci95_dB']; out['preregistered_verdict'] = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
    return out
res = {'label': 'independent replay, NOT the production model', 'coverage': coverage,
       'primary_2016_2024': analyse([q for q in preds if q['season'] != 2026], 'primary'),
       'secondary_2026_no_prior': analyse([q for q in preds if q['season'] == 2026], 'secondary'),
       'ties_skipped': 'games with margin 0 are skipped (none expected after overtime)'}
(HERE / 'replay.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
