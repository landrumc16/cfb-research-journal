"""C-20270102T0808Z-Q-068: same-conference FBS games between teams with no recent shared conference label ("new") vs
familiar pairings: share and no-prior replay Brier, weeks 5-14. Preregistered in preregistration.md. Replay as in
C-20270101T2007Z-Q-066/links.py. No team names written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20270102T0808Z-Q-068/new_pairs.py
"""
import gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
CONF = {}
def conf(s):
    assert s != 2025
    if s not in CONF:
        CONF[s] = {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
                   if r['team_fbs'] and r['team_conf'] and 'indep' not in r['team_conf'].lower()}
    return CONF[s]
def pairs(seasons):
    out = set()
    for s in seasons:
        c = conf(s); by = {}
        for t, v in c.items(): by.setdefault(v, []).append(t)
        for ts in by.values(): out |= {frozenset((a, b)) for a in ts for b in ts if a < b}
    return out
def replay(s):
    G = games(s); cf = conf(s); P = []
    for w in range(5, 15):
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0 or cf.get(x['home']) is None or cf.get(x['home']) != cf.get(x['away']): continue
            m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            P.append((frozenset((x['home'], x['away'])), (Phi(m / 16) - int(x['margin'] > 0)) ** 2))
    return P
def lookback(s, kind):
    L = [s - 2, s - 3, s - 4] if kind == 'primary' else ([2022, 2023, 2024] if s == 2026 else [s - 1, s - 2, s - 3])
    assert 2025 not in L and min(L) >= 2016
    return L
def measure(P, fam):
    new = [e for p, e in P if p not in fam]; old = [e for p, e in P if p in fam]
    return new, old, {'games': len(P), 'new_games': len(new), 'new_share': round(len(new) / len(P), 4),
                      'brier_new': round(float(np.mean(new)), 4) if new else None, 'brier_familiar': round(float(np.mean(old)), 4),
                      'gap': round(float(np.mean(new)) - float(np.mean(old)), 4) if new else None}
RP = {s: replay(s) for s in list(range(2019, 2025)) + [2026]}
out = {}
for kind, seasons in (('primary', [2020, 2021, 2022, 2023, 2024, 2026]), ('secondary', [2019, 2020, 2021, 2022, 2023, 2024, 2026])):
    by = {}
    for s in seasons:
        new, old, m = measure(RP[s], pairs(lookback(s, kind))); m['lookback'] = lookback(s, kind); by[s] = m
        if s == 2026 and kind == 'primary': n26, o26 = np.array(new), np.array(old)
    out[kind] = by
rng = np.random.default_rng(20270102)
B = [n26[rng.integers(0, len(n26), len(n26))].mean() - o26[rng.integers(0, len(o26), len(o26))].mean() for _ in range(2000)]
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
p = out['primary']; REF = [2021, 2022, 2023, 2024]; sh = [p[s]['new_share'] for s in REF]
v_sh, v_gap = p[2026]['new_share'], p[2026]['gap']
verdict = ('supported' if v_sh > max(sh) and ci[0] > 0 else
           'contradicted' if v_gap <= 0 or v_sh <= float(np.median(sh)) else 'inconclusive')
out |= {'new_share_2026': v_sh, 'new_share_ref_2021_2024': [min(sh), max(sh)], 'new_share_ref_median': round(float(np.median(sh)), 4),
        'gap_2026': v_gap, 'gap_ci95_2026': ci, 'gap_ref_2021_2024': [p[s]['gap'] for s in REF], 'preregistered_verdict': verdict}
(HERE / 'new_pairs.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if k not in ('primary', 'secondary')}, indent=1))
for k in ('primary', 'secondary'):
    for s, m in out[k].items(): print(k, s, m)
