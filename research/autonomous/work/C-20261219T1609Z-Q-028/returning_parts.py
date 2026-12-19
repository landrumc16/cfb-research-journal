"""Q-028: does the 2026 returning-production over-weighting recur in 2017-2024, and how do its parts behave?
Preregistered in preregistration.md (commit 0eaa20a2, pushed before analysis). Target seasons 2019-2024 only (pre-analysis correction); no 2025
file opened (R-2025-W6-14); regular season only (R-POST). Run from the repository root:
    python3 -I research/autonomous/work/C-20261219T1609Z-Q-028/returning_parts.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
TARGETS = list(range(2019, 2025)); COMP = 1.60 / 10.62
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
c = lambda t: ALIAS.get(t, t)


def rating(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
    seen, gs = set(), []
    for r in rows:
        if r['game_id'] in seen: continue
        seen.add(r['game_id']); gs.append(r)
    teams = sorted({c(g['team']) for g in gs} | {c(g['opp']) for g in gs}); ix = {t: i for i, t in enumerate(teams)}
    X = np.zeros((len(gs), len(teams) + 1)); y = np.zeros(len(gs))
    for k, g in enumerate(gs):
        X[k, ix[c(g['team'])]] = 1; X[k, ix[c(g['opp'])]] = -1; X[k, -1] = {'home': 1, 'away': -1}.get(g.get('site'), 0); y[k] = g['pf'] - g['pa']
    b = np.linalg.solve(X.T @ X + 0.01 * np.eye(X.shape[1]), X.T @ y); r = b[:-1] - b[:-1].mean()
    return {t: float(r[ix[t]]) for t in teams}


def foundation():
    F = json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']
    rec = {(c(r['team']), r['season']): r.get('recruiting') or {} for r in F}
    tal, cls = {}, {}
    for (t, s), rc in rec.items():
        if rc.get('mean_publisher_grade'): cls[(t, s)] = rc['mean_publisher_grade']
        cl = [rec.get((t, y)) for y in range(s - 3, s + 1)]
        if all(x and x.get('mean_publisher_grade') and x.get('grade_rated') for x in cl):
            tal[(t, s)] = sum(x['mean_publisher_grade'] * x['grade_rated'] for x in cl) / sum(x['grade_rated'] for x in cl)
    return tal, cls


def acquired(kind, s):
    assert s != 2025
    return {c(t): v for t, v in json.load(open(ROOT / f'data/knowledge/acquired/{kind}-{s}.json'))['data'].items()}


def z(d):
    v = np.array(list(d.values())); return {k: (x - v.mean()) / v.std() for k, x in d.items()}


def build():
    R = {s: rating(s) for s in range(2018, 2025)}
    tal, cls = foundation(); rows = []; match = {}
    for s in TARGETS:
        ret = acquired('returning', s); por = acquired('portal', s) if s >= 2022 else {}
        teams = [t for t in R[s] if t in R[s - 1] and (t, s) in tal and t in ret and ret[t].get('percentPPA') is not None]
        match[s] = {'fbs_rated': len(R[s]), 'with_inputs': len(teams)}
        Z = {k: z({t: f(t) for t in teams}) for k, f in (
            ('talent_z', lambda t: tal[(t, s)]), ('ret_z', lambda t: ret[t]['percentPPA']),
            ('pass_z', lambda t: ret[t].get('percentPassingPPA') or 0), ('rush_z', lambda t: ret[t].get('percentRushingPPA') or 0),
            ('recv_z', lambda t: ret[t].get('percentReceivingPPA') or 0), ('class_z', lambda t: cls.get((t, s), np.nan)))}
        pt = [t for t in teams if t in por]
        if pt:
            Z['portal_net_z'] = z({t: por[t]['net'] for t in pt}); Z['portal_in_z'] = z({t: por[t]['transfers_in'] for t in pt})
        for t in teams:
            rows.append({'season': s, 'team': t, 'R': R[s][t], 'Rp': R[s - 1][t], **{k: v.get(t, np.nan) for k, v in Z.items()}})
    sd = np.std([r['R'] for r in rows]); sdp = np.std([r['Rp'] for r in rows])
    for r in rows: r['y'] = r['R'] / sd; r['Rp_s'] = r['Rp'] / sdp
    return rows, match, sd


def fit(rows, cols):
    X = np.c_[np.ones(len(rows)), [[r[k] for k in cols] for r in rows]]
    return np.linalg.lstsq(X, np.array([r['y'] for r in rows]), rcond=None)[0][1:]


def cboot(rows, cols, seed=20261219):
    by = defaultdict(list)
    for r in rows: by[r['team']].append(r)
    teams = sorted(by); rng = np.random.default_rng(seed); B = []
    for _ in range(2000):
        B.append(fit([r for i in rng.integers(0, len(teams), len(teams)) for r in by[teams[i]]], cols))
    B = np.array(B); b = fit(rows, cols)
    return {k: {'coef': round(float(b[j]), 4), 'ci95': [round(float(np.percentile(B[:, j], q)), 4) for q in (2.5, 97.5)]} for j, k in enumerate(cols)}


def main():
    rows, match, sd = build()
    p1 = cboot(rows, ['Rp_s', 'talent_z', 'ret_z']); br = p1['ret_z']
    verdict = 'supported' if br['ci95'][1] < COMP else 'contradicted' if br['ci95'][0] > COMP else 'inconclusive'
    full = [r for r in rows if not np.isnan(r['class_z'])]
    p2 = cboot(full, ['Rp_s', 'talent_z', 'pass_z', 'rush_z', 'recv_z', 'class_z'])
    pr = [r for r in full if r['season'] >= 2022 and not np.isnan(r.get('portal_net_z', np.nan))]
    p2p = cboot(pr, ['Rp_s', 'talent_z', 'ret_z', 'class_z', 'portal_net_z'])
    p2pi = cboot(pr, ['Rp_s', 'talent_z', 'ret_z', 'class_z', 'portal_in_z'])
    no2021 = cboot([r for r in rows if r['season'] not in (2020, 2021)], ['Rp_s', 'talent_z', 'ret_z'])
    by_season = {s: round(float(fit([r for r in rows if r['season'] == s], ['Rp_s', 'talent_z', 'ret_z'])[2]), 3) for s in TARGETS}
    doc = {'question': 'Q-028', 'target_seasons': TARGETS, 'excluded': ['2025 (R-2025-W6-14)', '2026 (needs a 2025 rating; no returning-2026 file)', 'postseason (R-POST)'],
           'coverage': match, 'team_seasons': len(rows), 'target_sd_points': round(float(sd), 2),
           'workbook_comparator_sd_per_sd': round(COMP, 3),
           'P1': p1, 'preregistered_verdict': verdict,
           'P2_parts': {'n': len(full), **p2}, 'P2_portal_net_2022_2024': {'n': len(pr), **p2p}, 'P2_portal_in_2022_2024': {'n': len(pr), **p2pi},
           'sensitivity_without_2020_2021': no2021, 'ret_coef_by_season_descriptive': by_season,
           'defensive_returning_production': 'not retained [U]'}
    (HERE / 'returning_parts.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
