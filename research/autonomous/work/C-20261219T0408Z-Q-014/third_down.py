"""C-20261219T0408Z-Q-014: is third-down conversion beyond early-down success a persistent team trait?
Preregistered in preregistration.md (commit 9c095899, before analysis). Regular season only (R-POST); 2025 never loaded
(R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261219T0408Z-Q-014/third_down.py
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
            and (o.get('rush') or 0) + (o.get('db') or 0) >= 30 and (o.get('third') or 0) >= 1 and o.get('plays'))


def halves(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if ok(r)]
    off = defaultdict(list); de = defaultdict(list)
    for r in rows:
        off[canon(r['team'])].append((r['date'], r['off']))
        de[canon(r['opp'])].append((r['date'], r['off']))  # opponent's offense = this team's defense
    out = {}
    for side, D in (('off', off), ('def', de)):
        for t, g in D.items():
            g.sort(key=lambda x: x[0]); n = len(g); k = n // 2
            if k < 4 or n - k < 4:
                continue
            def agg(gs):
                c = sum(o['third_conv'] for _, o in gs); a = sum(o['third'] for _, o in gs)
                s_ = sum(o['succ'] - o['third_conv'] for _, o in gs); p = sum(o['plays'] - o['third'] for _, o in gs)
                return {'conv': c / a, 'att': a, 'early': s_ / p}
            out[(side, t)] = {'A': agg(g[:k]), 'B': agg(g[k:]), 'full': agg(g)}
    return out


def residualise(H, side, s):
    ks = [k for k in H if k[0] == side]
    x = np.array([H[k][h]['early'] for k in ks for h in 'AB']); y = np.array([H[k][h]['conv'] for k in ks for h in 'AB'])
    b = np.polyfit(x, y, 1)
    xf = np.array([H[k]['full']['early'] for k in ks]); yf = np.array([H[k]['full']['conv'] for k in ks]); bf = np.polyfit(xf, yf, 1)
    rows = []
    for k in ks:
        rA = H[k]['A']['conv'] - np.polyval(b, H[k]['A']['early']); rB = H[k]['B']['conv'] - np.polyval(b, H[k]['B']['early'])
        p = np.polyval(b, H[k]['A']['early'])
        rows.append({'season': s, 'team': k[1], 'rA': rA, 'rB': rB, 'eA': H[k]['A']['early'], 'eB': H[k]['B']['early'],
                     'nA': H[k]['A']['att'], 'nB': H[k]['B']['att'], 'pA': H[k]['A']['conv'], 'pB': H[k]['B']['conv'],
                     'rfull': H[k]['full']['conv'] - np.polyval(bf, H[k]['full']['early'])})
    return rows


def boot_r(rows, a, b, seed=20261219, reps=2000):
    rng = np.random.default_rng(seed); n = len(rows); X = np.array([r[a] for r in rows]); Y = np.array([r[b] for r in rows])
    B = [np.corrcoef(X[i], Y[i])[0, 1] for i in (rng.integers(0, n, n) for _ in range(reps))]
    return round(float(np.corrcoef(X, Y)[0, 1]), 3), [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]


def main():
    data = {s: halves(s) for s in SEASONS}
    res = {}
    for side in ('off', 'def'):
        rows = [r for s in SEASONS for r in residualise(data[s], side, s)]
        r, ci = boot_r(rows, 'rA', 'rB'); rc, cic = boot_r(rows, 'eA', 'eB')
        # binomial noise share of residual variance (per half)
        noise = np.mean([r_['pA'] * (1 - r_['pA']) / r_['nA'] for r_ in rows] + [r_['pB'] * (1 - r_['pB']) / r_['nB'] for r_ in rows])
        var = np.var([r_['rA'] for r_ in rows] + [r_['rB'] for r_ in rows], ddof=1)
        # season-to-season
        full = {(r_['season'], r_['team']): r_['rfull'] for r_ in rows}
        pairs = [(full[(s, t)], full[(s + 1, t)]) for (s, t) in full if s + 1 in SEASONS and (s + 1, t) in full]
        ss = {'pairs': len(pairs), 'r': round(float(np.corrcoef(*zip(*pairs))[0, 1]), 3) if pairs else None}
        res[side] = {'team_seasons': len(rows), 'split_half_r_residual': r, 'ci95': ci,
                     'split_half_r_early_down_proxy': rc, 'ci95_early': cic,
                     'residual_var_pp2': round(1e4 * float(var), 2), 'binomial_noise_var_pp2': round(1e4 * float(noise), 2),
                     'noise_share_of_residual_var': round(float(noise / var), 3),
                     'implied_true_sd_pp': round(100 * float(max(var - noise, 0)) ** .5, 2),
                     'mean_third_attempts_per_half': round(float(np.mean([r_['nA'] for r_ in rows] + [r_['nB'] for r_ in rows])), 1),
                     'season_to_season_residual': ss}
    o = res['off']; r, (lo, hi) = o['split_half_r_residual'], o['ci95']
    verdict = 'supported' if r >= .20 and lo > 0 else 'mixed' if lo > 0 else 'contradicted' if hi < .20 else 'inconclusive'
    doc = {'question': 'Q-014', 'seasons': SEASONS, 'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'early_down': 'proxy: success on non-third-down plays; true early-down success unknown [U]',
           'offense': res['off'], 'defense_descriptive': res['def'], 'preregistered_verdict': verdict}
    (HERE / 'third_down.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
