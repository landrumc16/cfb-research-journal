"""Q-029: are teams from conferences with little cross-conference exposure to top teams over- or under-rated by the
incumbent-method replay, judged by next-season cross-conference results? Preregistered in preregistration.md
(commit a795d7f5, pushed before analysis). Pairs 2016->17 ... 2023->24 only; 2025 never loaded (R-2025-W6-14);
regular season only (R-POST). Run from the repository root:
    python3 -I research/autonomous/work/C-20261220T0009Z-Q-029/conference_exposure.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
PAIRS = [(s, s + 1) for s in range(2016, 2024)]


def games(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
    by = defaultdict(dict)
    for r in rows: by[str(r['game_id'])][r['team']] = r
    return by


def ratings(s, feats, tg):
    recs = [r for r in feats if r['season'] == s and r['week'] >= 10 and r['x'].get('gap') is not None]
    use = []
    for r in recs:
        g = tg.get(str(r['game_id']), {})
        if r['home'] in g and r['away'] in g:
            use.append((r['home'], r['away'], 1 if g[r['home']].get('site') == 'home' else 0, r['x']['gap']))
    cnt = defaultdict(int)
    for h, a, _, _ in use: cnt[h] += 1; cnt[a] += 1
    use = [u for u in use if cnt[u[0]] >= 3 and cnt[u[1]] >= 3]
    teams = sorted({u[0] for u in use} | {u[1] for u in use}); ix = {t: i for i, t in enumerate(teams)}
    X = np.zeros((len(use), len(teams) + 1)); y = np.zeros(len(use))
    for k, (h, a, site, gp) in enumerate(use):
        X[k, ix[h]] = 1; X[k, ix[a]] = -1; X[k, -1] = site; y[k] = gp
    b = np.linalg.lstsq(np.r_[X, np.r_[np.ones(len(teams)), 0][None, :]], np.r_[y, 0], rcond=None)[0]
    return {t: float(b[ix[t]]) for t in teams}, float(b[-1]), len(use)


def conf_of(tg):
    c = {}
    for g in tg.values():
        for t, r in g.items(): c[t] = r.get('team_conf')
    return c


def main():
    feats = [r for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records'] if r['season'] != 2025]
    TG = {s: games(s) for s in range(2016, 2025)}
    obs, expo, meta = [], {}, {}
    for s, s1 in PAIRS:
        R, H, n = ratings(s, feats, TG[s]); meta[s] = {'rated': len(R), 'late_games': n, 'home_term': round(H, 2)}
        cs, c1 = conf_of(TG[s]), conf_of(TG[s1])
        top = set(sorted(R, key=R.get, reverse=True)[:25])
        ex = defaultdict(lambda: [0, 0]); per_team = defaultdict(lambda: [0, set()])
        for g in TG[s].values():
            if len(g) != 2: continue
            (t1, r1), (t2, r2) = g.items()
            for me, op in ((t1, t2), (t2, t1)):
                a, b_ = cs.get(me), cs.get(op)
                if not a or a == 'FBS Independents' or a == b_: continue
                ex[(a, s)][1] += 1; ex[(a, s)][0] += op in top
                per_team[(a, s)][0] += 1; per_team[(a, s)][1].add(me)
        for k, (hit, tot) in ex.items():
            expo[k] = {'share_vs_top25': hit / tot, 'xconf_games_per_team': per_team[k][0] / len(per_team[k][1]), 'games': tot}
        for g in TG[s1].values():
            if len(g) != 2: continue
            (t1, r1), (t2, r2) = g.items()
            if t1 not in R or t2 not in R: continue
            if not (cs.get(t1) == c1.get(t1) and cs.get(t2) == c1.get(t2)): continue
            if cs.get(t1) == cs.get(t2): continue
            for me, op, rm in ((t1, t2, r1), (t2, t1, r2)):
                obs.append({'s': s, 'conf': cs[me], 'd': R[me] - R[op], 'site': {'home': 1, 'away': -1}.get(rm.get('site'), 0),
                            'margin': rm['pf'] - rm['pa']})
    X = np.c_[np.ones(len(obs)), [o['d'] for o in obs], [o['site'] for o in obs]]
    b = np.linalg.lstsq(X, np.array([o['margin'] for o in obs], float), rcond=None)[0]
    for o, e in zip(obs, X @ b): o['res'] = o['margin'] - e
    cell = defaultdict(list)
    for o in obs:
        if o['conf'] != 'FBS Independents': cell[(o['conf'], o['s'])].append(o['res'])
    rows = [{'conf': c, 's': s, 'res': float(np.mean(v)), 'n': len(v), 'E': expo[(c, s)]['share_vs_top25'],
             'E2': expo[(c, s)]['xconf_games_per_team']} for (c, s), v in cell.items() if (c, s) in expo]
    def slope(rs, key='E'):
        w = np.array([r['n'] for r in rs], float); x = np.array([r[key] for r in rs]); y = np.array([r['res'] for r in rs])
        W = np.sqrt(w); return np.linalg.lstsq(np.c_[W, W * x], W * y, rcond=None)[0][1]
    Es = np.array([r['E'] for r in rows]); span = float(np.percentile(Es, 90) - np.percentile(Es, 10))
    confs = sorted({r['conf'] for r in rows}); rng = np.random.default_rng(20261220); B = []
    for _ in range(2000):
        pick = [confs[i] for i in rng.integers(0, len(confs), len(confs))]
        B.append(slope([r for c in pick for r in rows if r['conf'] == c]) * span)
    eff = float(slope(rows) * span); ci = [round(float(np.percentile(B, q)), 2) for q in (2.5, 97.5)]
    verdict = 'supported' if ci[0] > 0 and eff >= 2 else 'contradicted' if ci[0] > -2 and ci[1] < 2 else 'inconclusive'
    E2s = np.array([r['E2'] for r in rows]); span2 = float(np.percentile(E2s, 90) - np.percentile(E2s, 10))
    per_conf = {c: round(float(np.average([r['res'] for r in rows if r['conf'] == c], weights=[r['n'] for r in rows if r['conf'] == c])), 2) for c in confs}
    doc = {'question': 'Q-029', 'pairs': PAIRS, 'excluded': ['2025 (R-2025-W6-14): no 2024->25 or 2025->26 pair', 'postseason (R-POST)'],
           'rating_source': 'least squares on v8 incumbent-method replay pregame gaps, weeks >= 10 (reconstruction)', 'rating_meta': meta,
           'next_season_model': {'a': round(float(b[0]), 2), 'b': round(float(b[1]), 3), 'h': round(float(b[2]), 2), 'team_game_obs': len(obs)},
           'conference_seasons': len(rows), 'exposure_10_90_span': round(span, 3),
           'effect_points_over_span': round(eff, 2), 'ci95': ci, 'preregistered_verdict': verdict,
           'descriptive': {'effect_xconf_games_per_team_over_span': round(float(slope(rows, 'E2') * span2), 2),
                           'per_conference_mean_residual': per_conf,
                           'conference_exposure_mean': {c: round(float(np.mean([r['E'] for r in rows if r['conf'] == c])), 3) for c in confs}}}
    (HERE / 'conference_exposure.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
