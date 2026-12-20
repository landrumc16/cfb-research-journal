"""C-20261220T0408Z-Q-016: is close-late 'finish' (late SR minus overall SR) a stable staff trait?
Preregistered in preregistration.md (commit 2fe259a0, before analysis). Regular season only (R-POST); 2025 never loaded
(R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261220T0408Z-Q-016/finish.py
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


def agg(gs):
    lp = sum(o.get('late_plays') or 0 for _, o in gs); ls = sum(o.get('late_succ') or 0 for _, o in gs)
    pl = sum(o['plays'] for _, o in gs); sc = sum(o['succ'] for _, o in gs)
    return {'lp': lp, 'late_sr': ls / lp if lp else None, 'sr': sc / pl, 'finish': (ls / lp - sc / pl) if lp else None}


def build(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if ok(r)]
    D = {'off': defaultdict(list), 'def': defaultdict(list)}
    for r in rows:
        D['off'][canon(r['team'])].append((r['date'], r['off'])); D['def'][canon(r['opp'])].append((r['date'], r['off']))
    out = {}
    for side in D:
        for t, g in D[side].items():
            g.sort(key=lambda x: x[0]); k = len(g) // 2
            out[(side, t)] = {'A': agg(g[:k]), 'B': agg(g[k:]), 'full': agg(g), 'nA': k, 'nB': len(g) - k}
    return out


def coaches():
    F = json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']
    return {(canon(r['team']), r['season']): ((r.get('coaching') or {}).get('unambiguous_dominant_coach'),
                                             (r.get('coaching') or {}).get('same_dominant_coach_as_prior_season')) for r in F}


def split_half(data, side):
    rows = []
    for s in SEASONS:
        for (sd, t), v in data[s].items():
            if sd == side and v['nA'] >= 4 and v['nB'] >= 4 and v['A']['lp'] >= 15 and v['B']['lp'] >= 15:
                rows.append(v)
    a = np.array([v['A']['finish'] for v in rows]); b = np.array([v['B']['finish'] for v in rows])
    rng = np.random.default_rng(20261220); n = len(rows)
    B = [np.corrcoef(a[i], b[i])[0, 1] for i in (rng.integers(0, n, n) for _ in range(2000))]
    # binomial noise of the late-SR component (overall SR noise is small by comparison)
    noise = np.mean([v[h]['late_sr'] * (1 - v[h]['late_sr']) / v[h]['lp'] for v in rows for h in 'AB'])
    var = np.var(np.r_[a, b], ddof=1)
    return {'team_seasons': n, 'r': round(float(np.corrcoef(a, b)[0, 1]), 3), 'ci95': [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)],
            'mean_late_plays_per_half': round(float(np.mean([v[h]['lp'] for v in rows for h in 'AB'])), 1),
            'finish_var_pp2': round(1e4 * float(var), 1), 'late_binomial_noise_pp2': round(1e4 * float(noise), 1),
            'noise_share': round(float(noise / var), 3), 'mean_finish': round(float(np.mean(np.r_[a, b])), 4)}


def main():
    data = {s: build(s) for s in SEASONS}; C = coaches()
    prim = split_half(data, 'off'); de = split_half(data, 'def')
    r, (lo, hi) = prim['r'], prim['ci95']
    verdict = 'supported' if r >= .20 and lo > 0 else 'mixed' if lo > 0 else 'contradicted' if hi < .20 else 'inconclusive'
    groups = {'same_coach': [], 'changed_coach': []}
    for s in SEASONS:
        if s + 1 not in SEASONS:
            continue
        for (sd, t), v in data[s].items():
            w = data[s + 1].get((sd, t))
            if sd != 'off' or not w or v['full']['lp'] < 30 or w['full']['lp'] < 30:
                continue
            ua, _ = C.get((t, s), (None, None)); ub, same = C.get((t, s + 1), (None, None))
            if ua and ub and same is not None:
                groups['same_coach' if same else 'changed_coach'].append((v['full']['finish'], w['full']['finish']))
    ss = {}
    for g, pr in groups.items():
        x = np.array(pr); rng = np.random.default_rng(20261220)
        B = [np.corrcoef(x[i, 0], x[i, 1])[0, 1] for i in (rng.integers(0, len(x), len(x)) for _ in range(2000))]
        ss[g] = {'pairs': len(x), 'r': round(float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]), 3), 'ci95': [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]}
    doc = {'question': 'Q-016', 'seasons': SEASONS, 'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'definition': 'finish = close-late (4th quarter/OT, within 8) success rate minus overall (non-garbage) success rate',
           'within_season_offense': prim, 'preregistered_verdict': verdict,
           'within_season_defense_descriptive': de,
           'season_to_season_offense_descriptive_not_independent_of_C2': ss}
    (HERE / 'finish.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
