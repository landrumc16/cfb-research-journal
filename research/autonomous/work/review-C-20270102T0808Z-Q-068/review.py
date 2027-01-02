"""Desk B contrary checks for C-20270102T0808Z-Q-068 (new vs familiar conference pairings). Reuses new_pairs.py code up
to its replay step (the output write is asserted absent). 2025 never loaded. No team names written.
Run from the repository root: python3 -I research/autonomous/work/review-C-20270102T0808Z-Q-068/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20270102T0808Z-Q-068/new_pairs.py'
code = src.read_text().split('\nRP = ')[0]; assert "new_pairs.json" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, Phi, conf, pairs, lookback = g['games'], g['ridge'], g['Phi'], g['conf'], g['pairs'], g['lookback']
def replay(s):  # same as new_pairs.replay, also keeping |predicted margin|
    G = games(s); cf = conf(s); P = []
    for w in range(5, 15):
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0 or cf.get(x['home']) is None or cf.get(x['home']) != cf.get(x['away']): continue
            m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            P.append((frozenset((x['home'], x['away'])), (Phi(m / 16) - int(x['margin'] > 0)) ** 2, abs(m), abs(x['margin'])))
    return P
BINS = [(0, 7), (7, 14), (14, 1e9)]
res = {}
for s in [2020, 2021, 2022, 2023, 2024, 2026]:
    P = replay(s); fam = pairs(lookback(s, 'primary'))
    N = [p for p in P if p[0] not in fam]; F = [p for p in P if p[0] in fam]
    row = {'familiar_games': len(F), 'brier_familiar': round(float(np.mean([p[1] for p in F])), 4), 'brier_all_same_conf': round(float(np.mean([p[1] for p in P])), 4)}
    if N:
        row |= {'new_games': len(N), 'mean_abs_pred_new': round(float(np.mean([p[2] for p in N])), 2), 'mean_abs_pred_fam': round(float(np.mean([p[2] for p in F])), 2),
                'mean_abs_margin_new': round(float(np.mean([p[3] for p in N])), 2), 'mean_abs_margin_fam': round(float(np.mean([p[3] for p in F])), 2)}
        # gap reweighted: familiar Brier within |pred| bins, weighted to the new-pairing bin mix
        w, acc = 0, 0.0; strat = {}
        for lo, hi in BINS:
            n = [p[1] for p in N if lo <= p[2] < hi]; f = [p[1] for p in F if lo <= p[2] < hi]
            strat[f'{lo}-{hi if hi < 1e8 else "up"}'] = {'n_new': len(n), 'n_fam': len(f), 'brier_new': round(float(np.mean(n)), 4) if n else None, 'brier_fam': round(float(np.mean(f)), 4) if f else None}
            if n and f: acc += len(n) * (np.mean(n) - np.mean(f)); w += len(n)
        row |= {'by_pred_bin': strat, 'gap_bin_adjusted': round(float(acc / w), 4) if w else None}
    res[s] = row
ref = [res[s]['brier_familiar'] for s in [2021, 2022, 2023, 2024]]
out = {'by_season': res, 'familiar_brier_2026': res[2026]['brier_familiar'], 'familiar_brier_2021_2024': [min(ref), max(ref)],
       'rank_2026_familiar_worst_of_6': sorted(res, key=lambda s: -res[s]['brier_familiar']).index(2026) + 1}
(HERE / 'review.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
