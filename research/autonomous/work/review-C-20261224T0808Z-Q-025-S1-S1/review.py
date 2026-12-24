"""Independent review of C-20261224T0808Z-Q-025-S1-S1 (desk B, 2026-12-24). Re-uses the finding's code (not its output
step) and adds two difficulty strata that do not use the game's own result: (1) leave-one-game-out hindsight margin
(full-season ridge refitted without that game) and (2) the preseason prior gap (0.6 x previous final ratings + 2.5 home).
Also checks the stated mechanism: mean |predicted margin| in hindsight mismatches, early vs late.
2016-2024 regular season; 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261224T0808Z-Q-025-S1-S1/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T0808Z-Q-025-S1-S1/difficulty.py'
code = src.read_text().split("prim = compare(")[0]; assert "(HERE / 'difficulty.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
preds, games, ridge, compare = g['preds'], g['games'], g['ridge'], g['compare']
k = 0; extra = []
for s in range(2016, 2025):
    G = games(s); prior = {t: 0.6 * v for t, v in ridge(games(s - 1), {}, 1.0)[0].items()}
    for w in sorted({x['week'] for x in G}):
        if w > 14: continue
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            q = preds[k]; k += 1
            assert q['season'] == s and q['week'] == w
            rest = [y for y in G if y is not x]; r, h = ridge(rest, {}, 1.0)
            q['loo'] = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            q['pri'] = 2.5 * x['hfa'] + prior.get(x['home'], 0) - prior.get(x['away'], 0)
assert k == len(preds)
res = {'n': len(preds),
       'loo_hindsight_abs_lt_14': compare([q for q in preds if abs(q['loo']) < 14], True),
       'loo_hindsight_abs_ge_21': compare([q for q in preds if abs(q['loo']) >= 21]),
       'prior_gap_abs_lt_14': compare([q for q in preds if abs(q['pri']) < 14], True),
       'prior_gap_abs_ge_21': compare([q for q in preds if abs(q['pri']) >= 21]),
       'share_loo_abs_ge_21': {'early': round(float(np.mean([abs(q['loo']) >= 21 for q in preds if q['week'] <= 4])), 3),
                               'late': round(float(np.mean([abs(q['loo']) >= 21 for q in preds if q['week'] >= 5])), 3)},
       'mechanism_mean_abs_pred_margin_in_hindsight_21plus': {
           'early': round(float(np.mean([abs(q['m']) for q in preds if q['week'] <= 4 and abs(q['hm']) >= 21])), 2),
           'late': round(float(np.mean([abs(q['m']) for q in preds if q['week'] >= 5 and abs(q['hm']) >= 21])), 2),
           'mean_abs_hindsight_early': round(float(np.mean([abs(q['hm']) for q in preds if q['week'] <= 4 and abs(q['hm']) >= 21])), 2),
           'mean_abs_hindsight_late': round(float(np.mean([abs(q['hm']) for q in preds if q['week'] >= 5 and abs(q['hm']) >= 21])), 2)}}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
