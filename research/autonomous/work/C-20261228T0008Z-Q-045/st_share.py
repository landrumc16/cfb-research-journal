"""C-20261228T0008Z-Q-045: share of cross-team margin variance carried by special-teams points (FG points over
expectation + net return-TD points), per regular season 2016-2024 and 2026. Reuses Q-032's season(). League level
only. 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261228T0008Z-Q-045/st_share.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1225Z-Q-032/persistence.py'
code = src.read_text().split('\nS = {s: season(s)')[0]
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
S = list(range(2016, 2025)) + [2026]
def table(s):
    st = g['season'](s)[0]; m = defaultdict(list)
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] == 'regular' and r['team_fbs']: m[r['team']].append(r['pf'] - r['pa'])
    return [(d['fg_poe'], d['ret_td'], float(np.mean(m[t]))) for t, d in st.items() if m.get(t)]
def stats(T):
    fg, rt, M = (np.array(x) for x in zip(*T)); st = fg + rt
    return {'teams': len(T), 'A_share': float(np.cov(st, M)[0, 1] / np.var(M, ddof=1)), 'sd_st': float(np.std(st, ddof=1)),
            'sd_fg_poe': float(np.std(fg, ddof=1)), 'sd_ret_td': float(np.std(rt, ddof=1)), 'sd_margin': float(np.std(M, ddof=1))}
T = {s: table(s) for s in S}; V = {s: stats(T[s]) for s in S}
rng = np.random.default_rng(20261228); B = []
for _ in range(2000):
    B.append(stats([T[2026][i] for i in rng.integers(0, len(T[2026]), len(T[2026]))])['A_share'])
ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
ref = [V[s]['A_share'] for s in S[:-1]]; lo, hi = min(ref), max(ref); a = V[2026]['A_share']
verdict = 'supported' if (ci[0] > hi or ci[1] < lo) else 'contradicted' if lo <= a <= hi else 'inconclusive'
out = {'by_season': {s: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in V[s].items()} for s in S},
       'A_2026': round(a, 4), 'ci95_A_2026': ci, 'range_A_2016_2024': [round(lo, 4), round(hi, 4)], 'mean_A_2016_2024': round(float(np.mean(ref)), 4),
       'preregistered_verdict': verdict}
(HERE / 'st_share.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
