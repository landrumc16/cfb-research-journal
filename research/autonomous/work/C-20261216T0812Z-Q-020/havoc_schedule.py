"""Q-020: does a havoc defense push an early-down-struggling offense further behind schedule than additive averages
predict? Preregistered in preregistration.md (commit 3d252a53, pushed before analysis). Regular season only (R-POST);
2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261216T0812Z-Q-020/havoc_schedule.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]
F = ('plays', 'third', 'third_conv', 'succ', 'db', 'sacks', 'rush', 'rush_stuff')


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
    games = sorted((t[next(iter(t))]['date'], gid, sorted(t.values(), key=lambda r: r['team'])) for gid, t in g.items() if len(t) == 2)
    O = defaultdict(lambda: defaultdict(float)); D = defaultdict(lambda: defaultdict(float)); n = defaultdict(int)
    L = defaultdict(float); out = []; i = 0
    v = lambda o, k: o.get(k) or 0
    while i < len(games):
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]:
            j += 1
        for date, gid, (x, y) in games[i:j]:
            if n[x['team']] < 3 or n[y['team']] < 3:
                continue
            lg3, lgsr, lgc = L['third'] / L['plays'], L['succ'] / L['plays'], L['third_conv'] / L['third']
            for off, de in ((x, y), (y, x)):
                a, d, o = O[off['team']], D[de['team']], off['off']
                out.append({'season': s, 'gid': gid, 'date': date, 'off': off['team'], 'def': de['team'],
                            'off_third': a['third'] / a['plays'], 'sack_f': d['sacks'] / d['db'], 'stuff_f': d['rush_stuff'] / d['rush'],
                            'r_third': v(o, 'third') / o['plays'] - (a['third'] / a['plays'] + d['third'] / d['plays'] - lg3),
                            'r_sr': o['succ'] / o['plays'] - (a['succ'] / a['plays'] + d['succ'] / d['plays'] - lgsr),
                            'r_conv': (v(o, 'third_conv') / o['third'] - (a['third_conv'] / a['third'] + d['third_conv'] / d['third'] - lgc)) if o.get('third') else np.nan})
        for date, gid, (x, y) in games[i:j]:
            for me, op in ((x, y), (y, x)):
                for k in F:
                    O[me['team']][k] += v(me['off'], k); D[me['team']][k] += v(op['off'], k); L[k] += v(me['off'], k)
                n[me['team']] += 1
        i = j
    z = lambda a: (a - a.mean()) / a.std()
    hv = z(np.array([r['sack_f'] for r in out])) + z(np.array([r['stuff_f'] for r in out]))
    t3 = np.array([r['off_third'] for r in out])
    lo, hi = np.percentile(t3, [100 / 3, 200 / 3]); hvhi = np.percentile(hv, 200 / 3)
    dates = sorted(r['date'][:10] for r in out); med = dates[len(dates) // 2]
    for r, h in zip(out, hv):
        r['grp'] = 'struggling' if r['off_third'] >= hi else 'efficient' if r['off_third'] <= lo else 'mid'
        r['havoc'] = bool(h >= hvhi); r['late'] = r['date'][:10] > med
    return out


def did(rows, k):
    m = lambda g, h: np.nanmean([r[k] for r in rows if r['grp'] == g and r['havoc'] == h])
    return (m('struggling', True) - m('struggling', False)) - (m('efficient', True) - m('efficient', False))


def boot(rows, k, seed=20261216):
    by = defaultdict(list)
    for r in rows:
        by[(r['season'], r['gid'])].append(r)
    keys = sorted(by); rng = np.random.default_rng(seed); B = []
    for _ in range(2000):
        B.append(did([r for i in rng.integers(0, len(keys), len(keys)) for r in by[keys[i]]], k))
    return round(float(did(rows, k)), 4), [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]


def main():
    rows = [r for s in SEASONS for r in season_rows(s)]
    d, (l, u) = boot(rows, 'r_third')
    verdict = 'supported' if l > 0 and d >= .010 else 'mixed' if l > 0 else 'contradicted' if u < .010 else 'inconclusive'
    cells = {f'{g}_{"havoc" if h else "other"}': {'n': sum(1 for r in rows if r['grp'] == g and r['havoc'] == h),
             'mean_r_third': round(float(np.mean([r['r_third'] for r in rows if r['grp'] == g and r['havoc'] == h])), 4)}
             for g in ('struggling', 'mid', 'efficient') for h in (True, False)}
    sr, conv, late = boot(rows, 'r_sr'), boot(rows, 'r_conv'), boot([r for r in rows if r['late']], 'r_third')
    era = {nm: round(float(did([r for r in rows if r['season'] in ss], 'r_third')), 4)
           for nm, ss in (('2016-2020', range(2016, 2021)), ('2021-2024+2026', [2021, 2022, 2023, 2024, 2026]))}
    doc = {'question': 'Q-020', 'offense_games': len(rows), 'games': len({(r['season'], r['gid']) for r in rows}),
           'seasons': SEASONS, 'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'early_down_success': 'not in retained rows [U]; third-down share used as behind-schedule measure',
           'mean_third_share_residual': round(float(np.mean([r['r_third'] for r in rows])), 4),
           'cells': cells, 'did_third_share': d, 'ci95_did_third_share': [l, u],
           'descriptive': {'did_success_rate': {'did': sr[0], 'ci95': sr[1]}, 'did_third_conversion': {'did': conv[0], 'ci95': conv[1]},
                           'did_third_share_later_season': {'n_offense_games': sum(r['late'] for r in rows), 'did': late[0], 'ci95': late[1]},
                           'did_third_share_by_era': era},
           'threshold': 0.010, 'preregistered_verdict': verdict}
    (HERE / 'havoc_schedule.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
