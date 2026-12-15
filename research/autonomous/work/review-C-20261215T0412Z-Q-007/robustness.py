"""Independent review of C-20261215T0412Z-Q-007 (robustness and contrary-evidence checks).

Reuses the finding's league model definition but adds checks the finding did not run:
 1. Iowa's residual run share in every non-reserved regular season 2016-2024 and 2026 (2025 never loaded),
    to see whether 2024 was an unusual baseline.
 2. Leave-one-opponent-game-out defence measures (the finding's opponent averages include the game itself).
 3. Leave-one-Iowa-game-out range of D_resid (2026 minus 2024).
 4. Sack-excluded run share (rush / (rush + db - sacks)).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261215T0412Z-Q-007/robustness.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
TEAM = 'Iowa'
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]


def load(s):
    assert s != 2025
    return [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays') and r.get('off')]


def fit(rows, loo=False, nosack=False):
    tot = defaultdict(lambda: np.zeros(4))
    for r in rows:
        o = r['off']
        tot[r['opp']] += [o.get('rush_succ') or 0, o.get('rush') or 0, o.get('db_succ') or 0, o.get('db') or 0]
    out = []
    for r in rows:
        o = r['off']; rush = o.get('rush') or 0; db = o.get('db') or 0
        if rush + db < 30 or r['opp'] not in tot:
            continue
        v = tot[r['opp']].copy()
        if loo:  # remove the opposing offence's games vs this opponent = this game's opponent's own defence minus this game
            # this row is r['team']'s offence vs r['opp'] defence; exclude it from r['opp']'s allowed totals
            v -= [o.get('rush_succ') or 0, rush, o.get('db_succ') or 0, db]
        if v[1] <= 0 or v[3] <= 0:
            continue
        den = rush + db - ((o.get('sacks') or 0) if nosack else 0)
        m = r['pf'] - r['pa']
        out.append({'team': r['team'], 'week': r['week'], 'margin': m, 'rs': rush / den,
                    'x': [1, max(-28, min(28, m)), v[0] / v[1], v[2] / v[3]]})
    X = np.array([g['x'] for g in out]); y = np.array([g['rs'] for g in out])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    for g in out:
        g['exp'] = float(np.array(g['x']) @ b); g['resid'] = g['rs'] - g['exp']
    return out


def team_summary(games):
    by = defaultdict(list)
    for g in games:
        by[g['team']].append(g['resid'])
    means = {t: np.mean(v) for t, v in by.items() if len(v) >= 6}
    order = sorted(means, key=means.get, reverse=True)
    iowa = [g for g in games if g['team'] == TEAM]
    return {'n_iowa': len(iowa), 'rs_pp': round(100 * np.mean([g['rs'] for g in iowa]), 1),
            'exp_pp': round(100 * np.mean([g['exp'] for g in iowa]), 1),
            'resid_pp': round(100 * means[TEAM], 1) if TEAM in means else None,
            'rank': order.index(TEAM) + 1 if TEAM in means else None, 'of': len(order)}, iowa


def d(a, c, k):
    return 100 * (np.mean([g[k] for g in c]) - np.mean([g[k] for g in a]))


rows = {s: load(s) for s in SEASONS}
res = {'by_season_base': {}, 'variants': {}}
iowa = {}
for s in SEASONS:
    res['by_season_base'][s], iowa[s] = team_summary(fit(rows[s]))
for name, kw in (('loo_opponent_defence', {'loo': True}), ('sacks_excluded', {'nosack': True})):
    a = [g for g in fit(rows[2024], **kw) if g['team'] == TEAM]
    c = [g for g in fit(rows[2026], **kw) if g['team'] == TEAM]
    res['variants'][name] = {k: round(d(a, c, kk), 1) for k, kk in (('D_raw', 'rs'), ('D_exp', 'exp'), ('D_resid', 'resid'))}
a, c = iowa[2024], iowa[2026]
drops = [round(d([g for j, g in enumerate(a) if j != i], c, 'resid'), 1) for i in range(len(a))] + \
        [round(d(a, [g for j, g in enumerate(c) if j != i], 'resid'), 1) for i in range(len(c))]
res['leave_one_iowa_game_out_D_resid'] = {'min': min(drops), 'max': max(drops)}
prior = [res['by_season_base'][s]['resid_pp'] for s in SEASONS if s < 2024 and res['by_season_base'][s]['resid_pp'] is not None]
res['iowa_resid_2016_2023'] = {'mean': round(float(np.mean(prior)), 1), 'min': min(prior), 'max': max(prior), 'n_seasons': len(prior)}
(HERE / 'robustness.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
print(json.dumps(res, indent=1, default=str))
