"""C-20261216T0408Z-Q-013: do pass-heavy offenses lose more efficiency than run-heavy offenses against high-sack-rate
defenses, beyond the additive expectation? Preregistered in preregistration.md (commit 6d215249, before analysis).
Regular season only (R-POST); 2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261216T0408Z-Q-013/sack_clash.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]


def eligible(r):
    o = r.get('off') or {}
    return (r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and (o.get('rush') or 0) + (o.get('db') or 0) >= 30 and o.get('plays'))


def season_rows(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if eligible(r)]
    g = defaultdict(dict)
    for r in rows:
        g[r['game_id']][r['team']] = r
    games = sorted((t[next(iter(t))]['date'], gid, list(t.values())) for gid, t in g.items() if len(t) == 2)
    A = defaultdict(lambda: defaultdict(float)); n = defaultdict(int); L = [0.0, 0.0]
    out = []; i = 0
    while i < len(games):
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]:
            j += 1
        for date, gid, (x, y) in games[i:j]:
            if n[x['team']] < 3 or n[y['team']] < 3:
                continue
            lg = L[0] / L[1]
            for off, de in ((x, y), (y, x)):
                a, d = A[off['team']], A[de['team']]; o = off['off']
                exp_sr = a['succ'] / a['plays'] + d['succ_a'] / d['plays_a'] - lg
                exp_db = a['dbs'] / a['db'] + d['dbs_a'] / d['db_a'] - (L[2] / L[3] if len(L) > 2 else np.nan)
                out.append({'season': s, 'game_id': gid, 'off': off['team'], 'def': de['team'],
                            'db_share': a['db'] / (a['db'] + a['rush']), 'sack_rate': d['sk_f'] / d['db_a'],
                            'resid_sr': o['succ'] / o['plays'] - exp_sr,
                            'resid_db': (o['db_succ'] / o['db'] - exp_db) if o.get('db') else np.nan,
                            'game_sack_rate': (o.get('sacks') or 0) / o['db'] if o.get('db') else np.nan,
                            'exp_sack_rate': a['sk_t'] / a['db'] + d['sk_f'] / d['db_a'] - L[4] / L[3]})
        for date, gid, (x, y) in games[i:j]:
            for me, op in ((x, y), (y, x)):
                o, p = me['off'], op['off']; c = A[me['team']]
                c['succ'] += o['succ']; c['plays'] += o['plays']; c['db'] += o.get('db') or 0; c['rush'] += o.get('rush') or 0
                c['dbs'] += o.get('db_succ') or 0; c['sk_t'] += o.get('sacks') or 0
                c['succ_a'] += p['succ']; c['plays_a'] += p['plays']; c['db_a'] += p.get('db') or 0
                c['dbs_a'] += p.get('db_succ') or 0; c['sk_f'] += p.get('sacks') or 0
                n[me['team']] += 1
                if len(L) == 2:
                    L += [0.0, 0.0, 0.0]
                L[0] += o['succ']; L[1] += o['plays']; L[2] += o.get('db_succ') or 0; L[3] += o.get('db') or 0; L[4] += o.get('sacks') or 0
        i = j
    # terciles within season
    ds = np.array([r['db_share'] for r in out]); sk = np.array([r['sack_rate'] for r in out])
    lo, hi = np.percentile(ds, [100 / 3, 200 / 3]); skhi = np.percentile(sk, 200 / 3)
    for r in out:
        r['style'] = 'pass' if r['db_share'] >= hi else 'run' if r['db_share'] <= lo else 'mid'
        r['hisack'] = r['sack_rate'] >= skhi
    return out


def did(rows, key):
    m = lambda st, hs: np.nanmean([r[key] for r in rows if r['style'] == st and r['hisack'] == hs])
    return (m('pass', True) - m('pass', False)) - (m('run', True) - m('run', False))


def main():
    rows = [r for s in SEASONS for r in season_rows(s)]
    games = sorted({(r['season'], r['game_id']) for r in rows}); by = defaultdict(list)
    for r in rows:
        by[(r['season'], r['game_id'])].append(r)
    keys = {'resid_sr': 'resid_sr', 'resid_db': 'resid_db', 'sack_resid': 'sack_resid'}
    for r in rows:
        r['sack_resid'] = r['game_sack_rate'] - r['exp_sack_rate']
    point = {k: did(rows, k) for k in keys}
    rng = np.random.default_rng(20261216); B = {k: [] for k in keys}
    for _ in range(2000):
        b = [r for i in rng.integers(0, len(games), len(games)) for r in by[games[i]]]
        for k in keys:
            B[k].append(did(b, k))
    ci = {k: [round(float(np.percentile(B[k], q)), 4) for q in (2.5, 97.5)] for k in keys}
    d, (l, u) = point['resid_sr'], ci['resid_sr']
    verdict = ('supported' if u < 0 and d <= -0.015 else 'mixed' if u < 0 else 'contradicted' if l > -0.015 else 'inconclusive')
    cell = {f'{st}_{"hisack" if hs else "other"}': {'n': sum(1 for r in rows if r['style'] == st and r['hisack'] == hs),
            'mean_resid_sr': round(float(np.mean([r['resid_sr'] for r in rows if r['style'] == st and r['hisack'] == hs])), 4)}
            for st in ('pass', 'mid', 'run') for hs in (True, False)}
    era = {name: round(did([r for r in rows if r['season'] in ss], 'resid_sr'), 4)
           for name, ss in (('2016-2020', range(2016, 2021)), ('2021-2024+2026', [2021, 2022, 2023, 2024, 2026]))}
    z = lambda v: (v - v.mean()) / v.std()
    x1 = z(np.array([r['db_share'] for r in rows])); x2 = z(np.array([r['sack_rate'] for r in rows])); y = np.array([r['resid_sr'] for r in rows])
    b = np.linalg.lstsq(np.c_[np.ones(len(y)), x1, x2, x1 * x2], y, rcond=None)[0]
    doc = {'question': 'Q-013', 'offense_games': len(rows), 'games': len(games), 'seasons': SEASONS,
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'], 'early_down_share': 'not in retained rows [U]; overall dropback share used',
           'cells': cell, 'did_success_rate': round(d, 4), 'ci95_did_success_rate': ci['resid_sr'],
           'did_dropback_success': round(point['resid_db'], 4), 'ci95_did_dropback_success': ci['resid_db'],
           'did_sacks_per_dropback': round(point['sack_resid'], 4), 'ci95_did_sacks_per_dropback': ci['sack_resid'],
           'did_by_era': era, 'ols_resid_sr_per_sd': dict(zip(['intercept', 'db_share', 'sack_rate', 'interaction'], [round(float(v), 4) for v in b])),
           'threshold': 0.015, 'preregistered_verdict': verdict}
    (HERE / 'sack_clash.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
