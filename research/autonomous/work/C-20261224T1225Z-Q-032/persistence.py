"""C-20261224T1225Z-Q-032: do FG points over expectation and net return-TD points per game persist season to season?
Preregistered in preregistration.md. Pairs 2016->17 ... 2023->24; regular-season-only special-teams counts (D4);
2025 never opened. Run from repo root: python3 -I research/autonomous/work/C-20261224T1225Z-Q-032/persistence.py
"""
import gzip, hashlib, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
BINS = ['under_30', '30_39', '40_49', '50_plus']; SEASONS = range(2016, 2025)
def season(s):
    assert s != 2025
    f = json.load(open(ROOT / f'data/knowledge/acquired/special_teams_plays-{s}.json')); assert f.get('season_types') == ['regular']
    st = f['data']; g = defaultdict(int); su = defaultdict(float); pl = defaultdict(float)
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] != 'regular' or not r['team_fbs']: continue
        g[r['team']] += 1
        if r.get('off'): su[r['team']] += r['off']['succ']; pl[r['team']] += r['off']['plays']
    rate = {b: sum(v[f'fg_made_{b}'] for v in st.values()) / sum(v[f'fg_att_{b}'] for v in st.values()) for b in BINS}
    out = {}
    for t, x in st.items():
        if not g.get(t): continue
        poe = 3 * sum(x[f'fg_made_{b}'] - x[f'fg_att_{b}'] * rate[b] for b in BINS); att = sum(x[f'fg_att_{b}'] for b in BINS)
        out[t] = {'fg_poe': poe / g[t], 'fg_poe_att': poe / att if att else None,
                  'ret_td': 7 * (x['kickoff_return_td'] + x['punt_return_td'] - x['kickoff_return_td_allowed'] - x['punt_return_td_allowed'] - x['fg_block_td_allowed']) / g[t],
                  'off_sr': su[t] / pl[t] if pl[t] else None}
    return out, rate
S = {s: season(s) for s in SEASONS}
pairs = []
for s in range(2016, 2024):
    a, b = S[s][0], S[s + 1][0]
    for t in sorted(set(a) & set(b)): pairs.append({'team': t, 's': s, 'x': a[t], 'y': b[t]})
def r_and_slope(P, m):
    P = [p for p in P if p['x'][m] is not None and p['y'][m] is not None]
    x = np.array([p['x'][m] for p in P]); y = np.array([p['y'][m] for p in P])
    return float(np.corrcoef(x, y)[0, 1]), float(np.polyfit(x, y, 1)[0]), len(P)
def boot(P, m):
    sub = defaultdict(list)
    for p in P: sub[p['team']].append(p)
    k = sorted(sub); rng = np.random.default_rng(20261224); R = []
    for _ in range(2000): R.append(r_and_slope([p for i in rng.integers(0, len(k), len(k)) for p in sub[k[i]]], m)[0])
    return [round(float(np.percentile(R, q)), 3) for q in (2.5, 97.5)]
def block(P, m):
    r, sl, n = r_and_slope(P, m); return {'n_pairs': n, 'r': round(r, 3), 'ci95_r': boot(P, m), 'slope': round(sl, 3)}
def cls(b):
    lo, hi = b['ci95_r']; return 'persistent' if lo > 0 else 'negligible' if hi < 0.20 else 'unclear'
fg, rt = block(pairs, 'fg_poe'), block(pairs, 'ret_td'); c = (cls(fg), cls(rt))
verdict = 'supported' if c == ('persistent', 'persistent') else 'contradicted' if c == ('negligible', 'negligible') else \
          'mixed' if set(c) == {'persistent', 'negligible'} else 'inconclusive'
no20 = [p for p in pairs if p['s'] not in (2019, 2020)]
sd = {m: round(float(np.std([v[m] for s in SEASONS for v in S[s][0].values() if v[m] is not None])), 3) for m in ('fg_poe', 'ret_td', 'fg_poe_att')}
out = {'n_pairs': len(pairs), 'team_season_sd': sd, 'league_fg_rate_by_season': {s: {b: round(v, 3) for b, v in S[s][1].items()} for s in SEASONS},
       'primary': {'fg_poe_per_game': fg | {'class': c[0]}, 'net_return_td_per_game': rt | {'class': c[1]}}, 'preregistered_verdict': verdict,
       'secondary': {'b_off_success_rate_benchmark': block(pairs, 'off_sr'),
                     'c_without_pairs_touching_2020': {'fg_poe': block(no20, 'fg_poe'), 'ret_td': block(no20, 'ret_td')},
                     'd_fg_poe_per_attempt': block(pairs, 'fg_poe_att'),
                     'per_pair_r': {f'{s}-{s+1}': {m: round(r_and_slope([p for p in pairs if p['s'] == s], m)[0], 3) for m in ('fg_poe', 'ret_td')} for s in range(2016, 2024)}},
       'input_sha256': {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in [f'data/knowledge/acquired/special_teams_plays-{s}.json' for s in SEASONS] + [f'research/v8/team-games/{s}.json.gz' for s in SEASONS]}}
(HERE / 'persistence.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k not in ('input_sha256', 'league_fg_rate_by_season')}, indent=1))
