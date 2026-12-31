"""Independent review of C-20261231T0808Z-Q-059 (desk B, 2026-12-31). Imports the finding's games(), ridge() and conf()
(not its output step). Contrary check of evidence_against item 1: team-bootstrap CIs (2,000 reps, seed 20261231) for
the 2026 correlation between a team's rating and its non-conference opponents' mean rating, at each penalty, and the
2026 rank among the ten seasons at each penalty. 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261231T0808Z-Q-059/review.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261231T0808Z-Q-059/nonconf_gap.py'
code = src.read_text().split("\nout = {'by_season': {}}")[0]; assert "(HERE / 'nonconf_gap.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, conf, S, LAMS = g['games'], g['ridge'], g['conf'], g['S'], g['LAMS']
def pairs(s, lam):
    G = games(s); K = conf(s); r, _ = ridge(G, {}, lam); opp = defaultdict(list)
    for x in G:
        if K.get(x['home']) != K.get(x['away']) or K.get(x['home']) == 'FBS Independents': opp[x['home']].append(r[x['away']]); opp[x['away']].append(r[x['home']])
    return np.array([[r[t], np.mean(v)] for t, v in opp.items() if len(v) >= 2])
res = {}
for lam in LAMS:
    C = {s: float(np.corrcoef(*pairs(s, lam).T)[0, 1]) for s in S}
    P = pairs(2026, lam); rng = np.random.default_rng(20261231)
    B = [np.corrcoef(*P[rng.integers(0, len(P), len(P))].T)[0, 1] for _ in range(2000)]
    res[str(lam)] = {'corr_2026': round(C[2026], 3), 'ci95_2026': [round(float(np.percentile(B, 2.5)), 3), round(float(np.percentile(B, 97.5)), 3)],
                     'range_2016_2024': [round(min(C[s] for s in S[:-1]), 3), round(max(C[s] for s in S[:-1]), 3)],
                     'rank_2026_most_negative_is_1': 1 + sum(C[s] < C[2026] for s in S[:-1])}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
