"""C-20261219T1208Z-Q-015: is red-zone TD rate stable, or does it regress faster than overall efficiency?
Preregistered in preregistration.md (commit cd6eb6f4, before analysis). Regular season only (R-POST); 2025 never loaded
(R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261219T1208Z-Q-015/red_zone.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
canon = lambda t: ALIAS.get(t, t)


def ok(r):
    o = r.get('off') or {}
    return (r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and (o.get('rush') or 0) + (o.get('db') or 0) >= 30 and o.get('plays'))


def build(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if ok(r)]
    D = {'off': defaultdict(list), 'def': defaultdict(list)}
    for r in rows:
        D['off'][canon(r['team'])].append((r['date'], r['off'])); D['def'][canon(r['opp'])].append((r['date'], r['off']))
    out = {'off': {}, 'def': {}}
    agg = lambda gs: {'rz': sum(o.get('rz_td') or 0 for _, o in gs) / max(1, sum(o.get('rz_trips') or 0 for _, o in gs)),
                      'trips': sum(o.get('rz_trips') or 0 for _, o in gs),
                      'sr': sum(o['succ'] for _, o in gs) / sum(o['plays'] for _, o in gs)}
    for side in out:
        for t, g in D[side].items():
            g.sort(key=lambda x: x[0]); k = len(g) // 2
            A, B = agg(g[:k]), agg(g[k:])
            if k >= 4 and len(g) - k >= 4 and A['trips'] >= 5 and B['trips'] >= 5:
                out[side][t] = {'A': A, 'B': B, 'full': agg(g), 'season': s}
    return out


def main():
    data = {s: build(s) for s in SEASONS}
    res = {}
    for side in ('off', 'def'):
        rows = [dict(team=t, **v) for s in SEASONS for t, v in data[s][side].items()]
        a = lambda k, h: np.array([r[h][k] for r in rows])
        rzA, rzB, srA, srB = a('rz', 'A'), a('rz', 'B'), a('sr', 'A'), a('sr', 'B')
        # residual of rz on sr within season
        resA, resB = np.zeros(len(rows)), np.zeros(len(rows))
        for s in SEASONS:
            idx = np.array([i for i, r in enumerate(rows) if r['season'] == s])
            x = np.r_[srA[idx], srB[idx]]; y = np.r_[rzA[idx], rzB[idx]]; b = np.polyfit(x, y, 1)
            resA[idx] = rzA[idx] - np.polyval(b, srA[idx]); resB[idx] = rzB[idx] - np.polyval(b, srB[idx])
        r = lambda x, y: float(np.corrcoef(x, y)[0, 1])
        rng = np.random.default_rng(20261219); n = len(rows); B = []
        for _ in range(2000):
            i = rng.integers(0, n, n); B.append((r(srA[i], srB[i]) - r(rzA[i], rzB[i]), r(rzA[i], rzB[i]), r(srA[i], srB[i]), r(resA[i], resB[i])))
        B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], q)), 3) for q in (2.5, 97.5)]
        tr = np.r_[a('trips', 'A'), a('trips', 'B')]; pr = np.r_[rzA, rzB]
        noise = float(np.mean(pr * (1 - pr) / tr)); var = float(np.var(pr, ddof=1))
        full = {(r_['season'], r_['team']): r_['full'] for r_ in rows}
        prs = [(full[(s, t)], full[(s + 1, t)]) for (s, t) in full if s + 1 in SEASONS and (s + 1, t) in full]
        res[side] = {'team_seasons': n, 'r_rz': round(r(rzA, rzB), 3), 'ci95_r_rz': ci(1), 'r_sr': round(r(srA, srB), 3), 'ci95_r_sr': ci(2),
                     'delta_sr_minus_rz': round(r(srA, srB) - r(rzA, rzB), 3), 'ci95_delta': ci(0),
                     'r_rz_beyond_sr': round(r(resA, resB), 3), 'ci95_r_rz_beyond_sr': ci(3),
                     'mean_trips_per_half': round(float(tr.mean()), 1), 'rz_var_pp2': round(1e4 * var, 1),
                     'binomial_noise_pp2': round(1e4 * noise, 1), 'noise_share': round(noise / var, 3),
                     'season_to_season': {'pairs': len(prs), 'r_rz': round(r([p[0]['rz'] for p in prs], [p[1]['rz'] for p in prs]), 3),
                                          'r_sr': round(r([p[0]['sr'] for p in prs], [p[1]['sr'] for p in prs]), 3)}}
    lo, hi = res['off']['ci95_delta']
    verdict = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
    doc = {'question': 'Q-015', 'seasons': SEASONS, 'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'offense': res['off'], 'defense': res['def'], 'preregistered_verdict': verdict}
    (HERE / 'red_zone.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
