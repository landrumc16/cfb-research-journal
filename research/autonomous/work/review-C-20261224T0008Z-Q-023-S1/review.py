"""Independent review of C-20261224T0008Z-Q-023-S1 (desk B, 2026-12-24). Generalises the finding's definitions to any
season, checks it reproduces 2026 exactly, then replicates on the regular-season-only special-teams counts that
production regenerated for 2016-2024 (owner decision D4, production commit 8dfb7b21, 2026-12-23). Also a leave-one-out
out-of-sample R2 gain. 2025 never opened; postseason rows dropped (and the files hold regular-season games only).
Run from repo root: python3 -I research/autonomous/work/review-C-20261224T0008Z-Q-023-S1/review.py
"""
import gzip, hashlib, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
BINS = ['under_30', '30_39', '40_49', '50_plus']; M0 = ['off_sr', 'def_sr', 'to']; M1 = M0 + ['fg_poe', 'ret_td']
def season(s):
    assert s != 2025
    stf = json.load(open(ROOT / f'data/knowledge/acquired/special_teams_plays-{s}.json'))
    assert stf.get('season_types') == ['regular'], (s, stf.get('scope'))
    st = stf['data']
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular']
    by_game = defaultdict(dict)
    for r in rows: by_game[r['game_id']][r['team']] = r
    agg = defaultdict(lambda: defaultdict(float))
    nooff = 0
    for r in rows:
        if not r['team_fbs']: continue
        o = by_game[r['game_id']].get(r['opp'])
        if r.get('off') is None or (o is not None and o.get('off') is None): nooff += 1; continue  # no play data: game skipped
        a = agg[r['team']]; a['g'] += 1; a['margin'] += r['pf'] - r['pa']; a['succ'] += r['off']['succ']; a['plays'] += r['off']['plays']
        if o is None: continue
        a['dsucc'] += o['off']['succ']; a['dplays'] += o['off']['plays']; a['to'] += o['off']['turnovers'] - r['off']['turnovers']; a['g_to'] += 1
    rate = {b: sum(v[f'fg_made_{b}'] for v in st.values()) / sum(v[f'fg_att_{b}'] for v in st.values()) for b in BINS}
    out, miss = [], 0
    for t, a in agg.items():
        if t not in st: miss += 1; continue
        x = st[t]; g = a['g']
        out.append({'s': s, 'team': t, 'y': a['margin'] / g, 'off_sr': a['succ'] / a['plays'], 'def_sr': a['dsucc'] / a['dplays'], 'to': a['to'] / a['g_to'],
                    'fg_poe': 3 * sum(x[f'fg_made_{b}'] - x[f'fg_att_{b}'] * rate[b] for b in BINS) / g,
                    'ret_td': 7 * (x['kickoff_return_td'] + x['punt_return_td'] - x['kickoff_return_td_allowed'] - x['punt_return_td_allowed'] - x['fg_block_td_allowed']) / g})
    return out, (miss, nooff)
def design(D, cols, fe):
    X = [[1.0] + [d[c] for c in cols] for d in D]
    if fe:
        ss = sorted({d['s'] for d in D})[1:]; X = [x + [float(d['s'] == s) for s in ss] for x, d in zip(X, D)]
    return np.array(X), np.array([d['y'] for d in D])
def fit(D, cols, fe=False):
    X, y = design(D, cols, fe); b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    return 1 - e @ e / ((y - y.mean()) @ (y - y.mean())), b
def loo(D, cols, fe=False):
    X, y = design(D, cols, fe); H = X @ np.linalg.pinv(X.T @ X) @ X.T; e = (y - H @ y) / (1 - np.diag(H))
    return 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))
def summarise(D, fe=False, cluster='team'):
    r0, _ = fit(D, M0, fe); r1, b1 = fit(D, M1, fe)
    sub = defaultdict(list)
    for d in D: sub[d[cluster]].append(d)
    keys = sorted(sub); rng = np.random.default_rng(20261224); B, C = [], []
    for _ in range(2000):
        S = [d for i in rng.integers(0, len(keys), len(keys)) for d in sub[keys[i]]]
        a0, _ = fit(S, M0, fe); a1, bb = fit(S, M1, fe); B.append(a1 - a0); C.append(bb[4:6])
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    return {'n': len(D), 'R2_M0': round(float(r0), 4), 'R2_M1': round(float(r1), 4), 'dR2': round(float(r1 - r0), 4), 'ci95_dR2': ci(B),
            'loo_dR2': round(float(loo(D, M1, fe) - loo(D, M0, fe)), 4),
            'fg_poe_coef': round(float(b1[4]), 3), 'ci95_fg_poe': ci([c[0] for c in C]), 'ret_td_coef': round(float(b1[5]), 3), 'ci95_ret_td': ci([c[1] for c in C])}
res, inputs = {}, []
d26, m26 = season(2026); res['2026'] = summarise(d26) | {'teams_missing_st': m26}
orig = json.load(open(ROOT / 'research/autonomous/work/C-20261224T0008Z-Q-023-S1/special_teams.json'))
res['reproduces_finding_2026'] = abs(res['2026']['dR2'] - orig['dR2']) < 1e-4 and abs(res['2026']['R2_M1'] - orig['R2_M1']) < 1e-4
pool, per = [], {}
for s in range(2016, 2025):
    D, m = season(s); pool += D; r0, _ = fit(D, M0); r1, b = fit(D, M1)
    per[s] = {'n': len(D), 'teams_missing_st': m, 'dR2': round(float(r1 - r0), 4), 'loo_dR2': round(float(loo(D, M1) - loo(D, M0)), 4),
              'fg_poe_coef': round(float(b[4]), 2), 'ret_td_coef': round(float(b[5]), 2)}
res['per_season_2016_2024'] = per
for d in pool: d['ts'] = f"{d['team']}|{d['s']}"
res['pooled_2016_2024_season_fe_team_clustered'] = summarise(pool, fe=True)
res['share_seasons_dR2_above_0_01'] = round(sum(v['dR2'] > 0.01 for v in per.values()) / len(per), 3)
res['input_sha256'] = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
    [f'data/knowledge/acquired/special_teams_plays-{s}.json' for s in list(range(2016, 2025)) + [2026]] + [f'research/v8/team-games/{s}.json.gz' for s in list(range(2016, 2025)) + [2026]]}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: v for k, v in res.items() if k != 'input_sha256'}, indent=1))
