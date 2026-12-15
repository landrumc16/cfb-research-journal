"""Q-011: do season-to-date unit edges explain final margin beyond a pregame strength baseline?

Preregistered in preregistration.md (commit acd9ebeb, pushed before analysis). Regular season only (R-POST);
2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261215T1613Z-Q-011/unit_edges.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
DEV = [2016, 2017, 2018, 2019, 2020, 2021]
VAL = [2022, 2023, 2024, 2026]
KEYS = ('pf', 'pa', 'rs', 'r', 'ds', 'd', 'ss', 'p', 'rsa', 'ra', 'dsa', 'da', 'ssa', 'pa_n')


def season(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays') and r.get('off')]
    by_game = defaultdict(dict)
    for r in rows:
        by_game[r['game_id']][r['team']] = r
    games = []
    for gid, t in by_game.items():
        if len(t) != 2:
            continue
        a, b = sorted(t.values(), key=lambda r: (r.get('site') != 'home', r['team']))
        games.append((a['date'], gid, a, b))
    games.sort()
    acc = defaultdict(lambda: defaultdict(float)); n = defaultdict(int)
    out = []
    i = 0
    while i < len(games):  # process all games on the same date before updating profiles
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]:
            j += 1
        for date, gid, a, b in games[i:j]:
            if n[a['team']] >= 3 and n[b['team']] >= 3:
                pa_, pb = prof(acc[a['team']], n[a['team']]), prof(acc[b['team']], n[b['team']])
                d = ((pa_['ppg'] + pb['papg']) - (pb['ppg'] + pa_['papg'])) / 2
                edge = lambda off, al: (pa_[off] + pb[al]) - (pb[off] + pa_[al])
                out.append({'season': s, 'game_id': gid, 'a': a['team'], 'b': b['team'], 'margin': a['pf'] - a['pa'],
                            'home': 1 if a.get('site') == 'home' else 0, 'd': d,
                            'rush': edge('rsr', 'rsr_a'), 'pass': edge('dsr', 'dsr_a'), 'sr': edge('sr', 'sr_a')})
        for date, gid, a, b in games[i:j]:
            for me, op in ((a, b), (b, a)):
                o, x = me['off'], op['off']; c = acc[me['team']]
                c['pf'] += me['pf']; c['pa'] += me['pa']
                c['rs'] += o.get('rush_succ') or 0; c['r'] += o.get('rush') or 0
                c['ds'] += o.get('db_succ') or 0; c['d'] += o.get('db') or 0
                c['ss'] += o.get('succ') or 0; c['p'] += o.get('plays') or 0
                c['rsa'] += x.get('rush_succ') or 0; c['ra'] += x.get('rush') or 0
                c['dsa'] += x.get('db_succ') or 0; c['da'] += x.get('db') or 0
                c['ssa'] += x.get('succ') or 0; c['pa_n'] += x.get('plays') or 0
                n[me['team']] += 1
        i = j
    return out


def prof(c, k):
    f = lambda a, b: c[a] / c[b] if c[b] else np.nan
    return {'ppg': c['pf'] / k, 'papg': c['pa'] / k, 'rsr': f('rs', 'r'), 'dsr': f('ds', 'd'), 'sr': f('ss', 'p'),
            'rsr_a': f('rsa', 'ra'), 'dsr_a': f('dsa', 'da'), 'sr_a': f('ssa', 'pa_n')}


MODELS = {'M0': ['d', 'home'], 'M1': ['d', 'home', 'rush', 'pass'], 'M2': ['d', 'home', 'sr'],
          'M3': ['d', 'home', 'sr', 'rush', 'pass']}


def X(gs, cols):
    return np.array([[1.0] + [g[c] for c in cols] for g in gs])


def main():
    allg = [g for s in DEV + VAL for g in season(s)]
    allg = [g for g in allg if all(np.isfinite(g[k]) for k in ('d', 'rush', 'pass', 'sr'))]
    dev = [g for g in allg if g['season'] in DEV]; val = [g for g in allg if g['season'] in VAL]
    y_dev = np.array([g['margin'] for g in dev], float); y_val = np.array([g['margin'] for g in val], float)
    coefs, pred = {}, {}
    for m, cols in MODELS.items():
        b = np.linalg.lstsq(X(dev, cols), y_dev, rcond=None)[0]
        coefs[m] = dict(zip(['intercept'] + cols, [round(float(v), 3) for v in b]))
        pred[m] = X(val, cols) @ b
    se = {m: (y_val - p) ** 2 for m, p in pred.items()}
    rmse = lambda m, idx=None: float(np.sqrt(np.mean(se[m] if idx is None else se[m][idx])))
    rng = np.random.default_rng(20261215)
    pairs = {'T1_M1_vs_M0': ('M0', 'M1'), 'T2_M3_vs_M2': ('M2', 'M3'), 'desc_M1_vs_M2': ('M2', 'M1'), 'desc_M2_vs_M0': ('M0', 'M2')}
    boots = {k: [] for k in pairs}
    for _ in range(2000):
        idx = rng.integers(0, len(val), len(val))
        for k, (s_, r_) in pairs.items():
            boots[k].append(rmse(s_, idx) - rmse(r_, idx))
    tests = {}
    for k, (s_, r_) in pairs.items():
        tests[k] = {'simpler': s_, 'richer': r_, 'rmse_simpler': round(rmse(s_), 3), 'rmse_richer': round(rmse(r_), 3),
                    'improvement': round(rmse(s_) - rmse(r_), 3),
                    'ci95': [round(float(np.percentile(boots[k], q)), 3) for q in (2.5, 97.5)]}
    per_season = {}
    for s in VAL:
        idx = np.array([i for i, g in enumerate(val) if g['season'] == s])
        per_season[s] = {'n': len(idx), 'T1': round(rmse('M0', idx) - rmse('M1', idx), 3),
                         'T2': round(rmse('M2', idx) - rmse('M3', idx), 3), 'rmse_M0': round(rmse('M0', idx), 2)}
    t1, t2 = tests['T1_M1_vs_M0'], tests['T2_M3_vs_M2']
    t1_pass = t1['improvement'] >= 0.15 and t1['ci95'][0] > 0
    t2_pass = t2['ci95'][0] > 0
    if t1_pass and t2_pass:
        verdict = 'supported'
    elif t1_pass:
        verdict = 'mixed'
    elif t1['ci95'][1] < 0.15:
        verdict = 'contradicted'
    else:
        verdict = 'inconclusive'
    sd = lambda k: round(float(np.std([g[k] for g in dev])), 4)
    doc = {'question': 'Q-011', 'dev_seasons': DEV, 'val_seasons': VAL, 'n_dev': len(dev), 'n_val': len(val),
           'excluded': ['postseason (R-POST)', '2025 entire season (R-2025-W6-14)'],
           'predictor_sd_dev': {k: sd(k) for k in ('d', 'rush', 'pass', 'sr')},
           'corr_dev': {f'{a}~{b}': round(float(np.corrcoef([g[a] for g in dev], [g[b] for g in dev])[0, 1]), 3)
                        for a, b in (('d', 'rush'), ('d', 'pass'), ('d', 'sr'), ('rush', 'pass'), ('sr', 'pass'), ('sr', 'rush'))},
           'coefficients_dev': coefs, 'tests': tests, 'per_validation_season': per_season,
           'T1_pass': t1_pass, 'T2_pass': t2_pass, 'preregistered_verdict': verdict}
    (HERE / 'unit_edges.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
