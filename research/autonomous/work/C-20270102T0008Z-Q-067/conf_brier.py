"""C-20270102T0008Z-Q-067: per-conference no-prior replay Brier for same-conference FBS games in weeks 5-8, 2026 against
each conference's 2016-2019 and 2021-2024 seasons. Preregistered in preregistration.md. Replay as in
C-20270101T2007Z-Q-066/links.py. Conference level only; no team names written. 2025 never loaded.
Run from repo root: python3 -I research/autonomous/work/C-20270102T0008Z-Q-067/conf_brier.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi = g['games'], g['ridge'], g['Phi']
S = list(range(2016, 2025)) + [2026]; REF = [s for s in S if s not in (2020, 2026)]
def conf(s):
    assert s != 2025
    return {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
E = {}  # (season, conf) -> list of squared errors
for s in S:
    G = games(s); cf = conf(s); d = defaultdict(list)
    for w in range(5, 9):
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            c = cf.get(x['home'])
            if c is None or c != cf.get(x['away']) or 'indep' in c.lower(): continue
            m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            d[c].append((Phi(m / 16) - int(x['margin'] > 0)) ** 2)
    for c, v in d.items(): E[(s, c)] = v
confs26 = sorted(c for (s, c) in E if s == 2026)
table, elig = {}, []
for c in confs26:
    ref = {s: E[(s, c)] for s in REF if len(E.get((s, c), [])) >= 10}
    row = {'n_2026': len(E[(2026, c)]), 'brier_2026': round(float(np.mean(E[(2026, c)])), 4),
           'ref_seasons': len(ref), 'ref_briers': {s: round(float(np.mean(v)), 4) for s, v in ref.items()}}
    if (2020, c) in E: row['brier_2020'] = round(float(np.mean(E[(2020, c)])), 4)
    if len(ref) >= 3:
        rb = [float(np.mean(v)) for v in ref.values()]; med, mx = float(np.median(rb)), max(rb)
        row |= {'ref_median': round(med, 4), 'ref_max': round(mx, 4), 'above_median': row['brier_2026'] > med, 'above_max': row['brier_2026'] > mx,
                'excess': round(len(E[(2026, c)]) * (float(np.mean(E[(2026, c)])) - med), 4)}
        elig.append(c)
    table[c] = row
pos = {c: table[c]['excess'] for c in elig if table[c]['excess'] > 0}; tot = sum(pos.values())
share = {c: round(v / tot, 4) for c, v in pos.items()} if tot else {}
n_above = sum(table[c]['above_median'] for c in elig); top = max(share.values()) if share else 0.0
half = n_above >= len(elig) / 2
verdict = 'supported' if half and top <= 0.40 else 'contradicted' if (not half) or top > 0.60 else 'inconclusive'
allsq = [e for c in confs26 for e in E[(2026, c)]]
loo = {c: round(float(np.mean([e for k in confs26 if k != c for e in E[(2026, k)]])), 4) for c in confs26}
out = {'by_conference': table, 'eligible': elig, 'n_above_median': n_above, 'n_above_max': sum(table[c]['above_max'] for c in elig),
       'positive_excess_share': share, 'max_excess_share': top, 'brier_2026_same_conf_all': round(float(np.mean(allsq)), 4),
       'n_2026_same_conf': len(allsq), 'leave_one_conference_out_2026': loo, 'preregistered_verdict': verdict}
(HERE / 'conf_brier.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
