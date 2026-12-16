"""C-20261216T1208Z-Q-017: do programs whose talent outranks their efficiency close the gap next season, and does
over-achievement persist? Preregistered in preregistration.md (commit 8f25fd99, before analysis). Regular season only
(R-POST); 2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261216T1208Z-Q-017/talent_gap.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
canon = lambda t: ALIAS.get(t, t)
SEASONS = [2019, 2020, 2021, 2022, 2023, 2024]


def pct(d):
    ks = list(d); v = np.array([d[k] for k in ks]); r = v.argsort().argsort()
    return {k: 100 * r[i] / (len(ks) - 1) for i, k in enumerate(ks)}


def efficiency(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and ((r.get('off') or {}).get('rush') or 0) + ((r.get('off') or {}).get('db') or 0) >= 30 and r['off'].get('plays')]
    teams = sorted({canon(r['team']) for r in rows} | {canon(r['opp']) for r in rows}); ix = {t: i for i, t in enumerate(teams)}
    T = len(teams); X = np.zeros((len(rows), 2 * T)); y = np.zeros(len(rows))
    for k, r in enumerate(rows):
        X[k, ix[canon(r['team'])]] = 1; X[k, T + ix[canon(r['opp'])]] = 1; y[k] = r['off']['succ'] / r['off']['plays']
    # sum-to-zero by centring: solve least squares with intercept, small ridge for identifiability
    A = np.c_[np.ones(len(rows)), X]; reg = 1e-6 * np.eye(A.shape[1]); reg[0, 0] = 0
    b = np.linalg.solve(A.T @ A + reg, A.T @ y)
    o, d = b[1:T + 1] - b[1:T + 1].mean(), b[T + 1:] - b[T + 1:].mean()
    games = defaultdict(int)
    for r in rows: games[canon(r['team'])] += 1
    return {t: o[ix[t]] - d[ix[t]] for t in teams if games[t] >= 6}


def talent():
    F = json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']
    rec = {(canon(r['team']), r['season']): r.get('recruiting') or {} for r in F}
    coach = {(canon(r['team']), r['season']): (r.get('coaching') or {}).get('same_dominant_coach_as_prior_season') for r in F}
    out = {}
    for (t, s) in rec:
        cls = [rec.get((t, y)) for y in range(s - 3, s + 1)]
        if all(c and c.get('mean_publisher_grade') and c.get('grade_rated') for c in cls):
            out[(t, s)] = sum(c['mean_publisher_grade'] * c['grade_rated'] for c in cls) / sum(c['grade_rated'] for c in cls)
    return out, coach


def build():
    tal, coach = talent(); E, TP = {}, {}
    for s in SEASONS:
        eff = efficiency(s); common = [t for t in eff if (t, s) in tal]
        ep = pct({t: eff[t] for t in common}); tp = pct({t: tal[(t, s)] for t in common})
        for t in common: E[(t, s)] = ep[t]; TP[(t, s)] = tp[t]
    # within-season talent line for residuals
    R = {}
    for s in SEASONS:
        ks = [k for k in E if k[1] == s]; x = np.array([TP[k] for k in ks]); yv = np.array([E[k] for k in ks])
        bb = np.polyfit(x, yv, 1)
        for k, xi, yi in zip(ks, x, yv): R[k] = yi - np.polyval(bb, xi)
    pairs = [{'team': t, 's': s, 'eff': E[(t, s)], 'eff1': E[(t, s + 1)], 'tal': TP[(t, s)], 'r': R[(t, s)], 'r1': R[(t, s + 1)],
              'same_coach': coach.get((t, s + 1))}
             for (t, s) in E if (t, s + 1) in E]
    return pairs


def fit(ps):
    y = np.array([p['eff1'] for p in ps]); X = np.c_[np.ones(len(ps)), [p['eff'] for p in ps], [p['tal'] for p in ps]]
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = np.array([p['r'] for p in ps]); r1 = np.array([p['r1'] for p in ps])
    Xp = np.c_[np.ones(len(ps)), np.where(r > 0, r, 0), np.where(r <= 0, r, 0)]
    bp = np.linalg.lstsq(Xp, r1, rcond=None)[0]
    return {'b_eff': b[1], 'c_talent': b[2], 'rho_over': bp[1], 'rho_under': bp[2], 'rho_diff': bp[1] - bp[2]}


def closing(ps):
    out = {}
    for name, sel in (('talent_above_eff_by_20', lambda p: p['tal'] - p['eff'] >= 20), ('eff_above_talent_by_20', lambda p: p['tal'] - p['eff'] <= -20)):
        g = [p for p in ps if sel(p)]
        shrink = [abs(p['tal'] - p['eff1']) <= abs(p['tal'] - p['eff']) / 2 for p in g]  # gap vs same talent
        out[name] = {'n': len(g), 'share_gap_halved': round(float(np.mean(shrink)), 3) if g else None,
                     'mean_eff_change': round(float(np.mean([p['eff1'] - p['eff'] for p in g])), 2) if g else None}
    return out


def boot(ps, seed=20261216, reps=2000):
    teams = sorted({p['team'] for p in ps}); by = defaultdict(list)
    for p in ps: by[p['team']].append(p)
    rng = np.random.default_rng(seed); B = defaultdict(list)
    for _ in range(reps):
        b = [p for i in rng.integers(0, len(teams), len(teams)) for p in by[teams[i]]]
        for k, v in fit(b).items(): B[k].append(v)
    return {k: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)] for k, v in B.items()}, len(teams)


def main():
    ps = build(); pt = fit(ps); ci, nteams = boot(ps)
    c_ok, o_ok = ci['c_talent'][0] > 0, ci['rho_over'][0] > 0
    verdict = ('supported' if c_ok and o_ok else 'mixed' if c_ok != o_ok else
               'contradicted' if ci['c_talent'][1] <= 0 and ci['rho_over'][1] <= 0 else 'inconclusive')
    no2020 = [p for p in ps if p['s'] not in (2019, 2020)]
    same = [p for p in ps if p['same_coach'] is True]; chg = [p for p in ps if p['same_coach'] is False]
    r3 = lambda d: {k: round(float(v), 4) for k, v in d.items()}
    doc = {'question': 'Q-017', 'pairs': len(ps), 'teams': nteams, 'pair_seasons': sorted({p['s'] for p in ps}),
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'primary': r3(pt), 'ci95': ci, 'preregistered_verdict': verdict,
           'closing_descriptive': closing(ps),
           'without_2020_pairs': {'n': len(no2020), **r3(fit(no2020))},
           'same_coach': {'n': len(same), **r3(fit(same))}, 'changed_coach': {'n': len(chg), **r3(fit(chg))},
           'corr_talent_eff_same_season': round(float(np.corrcoef([p['tal'] for p in ps], [p['eff'] for p in ps])[0, 1]), 3)}
    (HERE / 'talent_gap.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
