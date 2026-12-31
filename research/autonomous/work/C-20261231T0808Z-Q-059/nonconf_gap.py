"""C-20261231T0808Z-Q-059: strength gap in FBS non-conference games, 2016-2024 and 2026, ridge ratings at penalties
0.01, 1.0 and 3.0. Reuses games() and ridge() from C-20261223T1608Z-Q-025-S1/replay.py. League level only; 2025 never
loaded. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261231T0808Z-Q-059/nonconf_gap.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; LAMS = (0.01, 1.0, 3.0)
def conf(s):
    assert s != 2025
    return {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
out = {'by_season': {}}; gaps26 = None
for s in S:
    G = games(s); K = conf(s)
    nc = lambda x: K.get(x['home']) != K.get(x['away']) or K.get(x['home']) == 'FBS Independents'
    d = {'nonconf_games': sum(1 for x in G if nc(x)), 'conf_games': sum(1 for x in G if not nc(x))}
    for lam in LAMS:
        r, _ = ridge(G, {}, lam)
        gn = [abs(r[x['home']] - r[x['away']]) for x in G if nc(x)]; gc = [abs(r[x['home']] - r[x['away']]) for x in G if not nc(x)]
        opp = defaultdict(list)
        for x in G:
            if nc(x): opp[x['home']].append(r[x['away']]); opp[x['away']].append(r[x['home']])
        T = [t for t, v in opp.items() if len(v) >= 2]
        corr = float(np.corrcoef([r[t] for t in T], [np.mean(opp[t]) for t in T])[0, 1])
        d[f'pen{lam}'] = {'nonconf_mean_abs_gap': round(float(np.mean(gn)), 3), 'conf_mean_abs_gap': round(float(np.mean(gc)), 3), 'own_vs_nonconf_opp_corr': round(corr, 3), 'teams_corr': len(T)}
        if s == 2026 and lam == 1.0: gaps26 = np.array(gn)
    out['by_season'][s] = d
rng = np.random.default_rng(20261231); B = [gaps26[rng.integers(0, len(gaps26), len(gaps26))].mean() for _ in range(2000)]
ci = [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
mx = {lam: max(out['by_season'][s][f'pen{lam}']['nonconf_mean_abs_gap'] for s in S[:-1]) for lam in LAMS}
v = {lam: out['by_season'][2026][f'pen{lam}']['nonconf_mean_abs_gap'] for lam in LAMS}
verdict = 'supported' if ci[0] > mx[1.0] and all(v[l] > mx[l] for l in LAMS) else 'contradicted' if v[1.0] <= mx[1.0] else 'inconclusive'
out |= {'nonconf_gap_2026': {str(l): v[l] for l in LAMS}, 'max_2016_2024': {str(l): mx[l] for l in LAMS}, 'ci95_2026_pen1': ci, 'preregistered_verdict': verdict}
(HERE / 'nonconf_gap.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'by_season'}, indent=1))
for s in S: print(s, out['by_season'][s]['nonconf_games'], {l: (out['by_season'][s][f'pen{l}']['nonconf_mean_abs_gap'], out['by_season'][s][f'pen{l}']['own_vs_nonconf_opp_corr']) for l in LAMS})
