"""Q-012: success-rate gap vs explosive-play-rate gap for who wins; favorites vs underdogs.
Preregistered in preregistration.md (commit fe84b39c, pushed before analysis). Regular season only (R-POST);
2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261216T0010Z-Q-012/sr_vs_ex.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]
HOME_PTS = 2.5


def season(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays') and r.get('off')]
    g = defaultdict(dict)
    for r in rows:
        g[r['game_id']][r['team']] = r
    games = sorted(((a['date'], gid, a, b) for gid, t in g.items() if len(t) == 2
                    for a, b in [sorted(t.values(), key=lambda r: (r.get('site') != 'home', r['team']))]), key=lambda x: (x[0], x[1]))
    pf, pa, n = defaultdict(float), defaultdict(float), defaultdict(int)
    out, i = [], 0
    while i < len(games):
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]:
            j += 1
        for _, gid, a, b in games[i:j]:
            oa, ob = a['off'], b['off']
            ok = all(((o.get('rush') or 0) + (o.get('db') or 0)) >= 30 and o.get('plays') for o in (oa, ob))
            if not ok or a['pf'] == a['pa']:
                continue
            exp = None
            if n[a['team']] >= 3 and n[b['team']] >= 3:
                exp = ((pf[a['team']] / n[a['team']] + pa[b['team']] / n[b['team']]) -
                       (pf[b['team']] / n[b['team']] + pa[a['team']] / n[a['team']])) / 2 + (HOME_PTS if a.get('site') == 'home' else 0)
            out.append({'season': s, 'gid': gid, 'a': a['team'], 'b': b['team'], 'win': int(a['pf'] > a['pa']),
                        'sr': oa['succ'] / oa['plays'] - ob['succ'] / ob['plays'],
                        'ex': (oa.get('expl') or 0) / oa['plays'] - (ob.get('expl') or 0) / ob['plays'], 'exp': exp})
        for _, gid, a, b in games[i:j]:
            for me in (a, b):
                pf[me['team']] += me['pf']; pa[me['team']] += me['pa']; n[me['team']] += 1
        i = j
    return out


def logit_ll(X, y, iters=50):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p)
        step = np.linalg.solve(X.T @ (X * W[:, None]) + 1e-9 * np.eye(X.shape[1]), X.T @ (y - p))
        b += step
        if np.max(np.abs(step)) < 1e-10:
            break
    p = np.clip(1 / (1 + np.exp(-X @ b)), 1e-12, 1 - 1e-12)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)), b


def p1(idx, Z, y):
    one = np.ones(len(idx))
    full, b = logit_ll(np.c_[one, Z[idx]], y[idx])
    no_sr, _ = logit_ll(np.c_[one, Z[idx][:, 1]], y[idx])
    no_ex, _ = logit_ll(np.c_[one, Z[idx][:, 0]], y[idx])
    return {'logloss_full': full, 'unique_sr': no_sr - full, 'unique_ex': no_ex - full, 'coef_sr': b[1], 'coef_ex': b[2]}


def main():
    games = [g for s in SEASONS for g in season(s)]
    sr = np.array([g['sr'] for g in games]); ex = np.array([g['ex'] for g in games]); y = np.array([g['win'] for g in games], float)
    Z = np.c_[(sr - sr.mean()) / sr.std(), (ex - ex.mean()) / ex.std()]
    n = len(games); rng = np.random.default_rng(20261216)
    base = p1(np.arange(n), Z, y)
    # P2 classification
    fav = []
    for g in games:
        if g['exp'] is None or abs(g['exp']) < 0.5:
            continue
        fav_is_a = g['exp'] > 0
        fav_won = (g['win'] == 1) == fav_is_a
        sgn = 1 if g['win'] == 1 else -1  # winner perspective
        w_sr, w_ex = sgn * g['sr'] > 0, sgn * g['ex'] > 0
        fav.append({'underdog_won': not fav_won, 'ex_only': w_ex and not w_sr, 'sr_only': w_sr and not w_ex,
                    'both': w_sr and w_ex, 'neither': not w_sr and not w_ex, 'season': g['season']})
    m = len(fav)
    def p2(ids):
        ud = [fav[i] for i in ids if fav[i]['underdog_won']]; fv = [fav[i] for i in ids if not fav[i]['underdog_won']]
        sh = lambda xs, k: float(np.mean([x[k] for x in xs]))
        return {k: (sh(ud, k), sh(fv, k)) for k in ('ex_only', 'sr_only', 'both', 'neither')}, len(ud), len(fv)
    p2_base, n_ud, n_fv = p2(range(m))
    B = {'sr_gt_ex': 0, 'd_ex': [], 'd_sr': []}
    for _ in range(2000):
        bi = rng.integers(0, n, n); r = p1(bi, Z, y)
        B['sr_gt_ex'] += r['unique_sr'] > r['unique_ex']
        bj = rng.integers(0, m, m); q, _, _ = p2(bj)
        B['d_ex'].append(q['ex_only'][0] - q['ex_only'][1]); B['d_sr'].append(q['sr_only'][0] - q['sr_only'][1])
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    p_sr = B['sr_gt_ex'] / 2000
    P1 = 'SR more' if p_sr >= .95 else 'EX more' if p_sr <= .05 else 'comparable'
    d_ex = p2_base['ex_only'][0] - p2_base['ex_only'][1]; c = ci(B['d_ex'])
    if d_ex >= .05 and c[0] > 0:
        P2 = 'differs'
    elif d_ex <= -.05 and c[1] < 0:
        P2 = 'differs (reverse)'
    elif c[0] > -.05 and c[1] < .05:
        P2 = 'no material difference'
    else:
        P2 = 'unclear'
    if P1 == 'SR more' and P2 == 'differs':
        verdict = 'supported'
    elif P1 == 'EX more' or (P1 == 'SR more' and P2 in ('no material difference', 'differs (reverse)')):
        verdict = 'contradicted'
    elif (P1 == 'SR more' and P2 == 'unclear') or (P1 == 'comparable' and P2 == 'differs'):
        verdict = 'mixed'
    else:
        verdict = 'inconclusive'
    per_season = {}
    for s in SEASONS:
        idx = np.array([i for i, g in enumerate(games) if g['season'] == s]); r = p1(idx, Z, y)
        per_season[s] = {'n': len(idx), 'unique_sr': round(r['unique_sr'], 4), 'unique_ex': round(r['unique_ex'], 4)}
    hit = lambda v: round(float(np.mean((v > 0) == (y == 1))), 3)
    doc = {'question': 'Q-012', 'seasons': SEASONS, 'excluded': ['postseason (R-POST)', '2025 entire season (R-2025-W6-14)', 'ties'],
           'games': n, 'gap_sd': {'sr': round(float(sr.std()), 4), 'ex': round(float(ex.std()), 4)},
           'corr_sr_ex': round(float(np.corrcoef(sr, ex)[0, 1]), 3),
           'P1': {'logloss_full': round(base['logloss_full'], 4), 'unique_sr': round(base['unique_sr'], 4),
                  'unique_ex': round(base['unique_ex'], 4), 'coef_per_sd': {'sr': round(base['coef_sr'], 3), 'ex': round(base['coef_ex'], 3)},
                  'p_sr_unique_gt_ex': p_sr, 'result': P1},
           'P2': {'games_with_favorite': m, 'underdog_wins': n_ud, 'favorite_wins': n_fv,
                  'shares_underdog_wins_vs_favorite_wins': {k: [round(a, 4), round(b, 4)] for k, (a, b) in p2_base.items()},
                  'delta_ex_only': round(d_ex, 4), 'ci95_delta_ex_only': c,
                  'delta_sr_only': round(p2_base['sr_only'][0] - p2_base['sr_only'][1], 4), 'ci95_delta_sr_only': ci(B['d_sr']),
                  'result': P2},
           'descriptive': {'higher_sr_wins': hit(sr), 'higher_ex_wins': hit(ex), 'per_season_P1': per_season},
           'preregistered_verdict': verdict}
    (HERE / 'sr_vs_ex.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
