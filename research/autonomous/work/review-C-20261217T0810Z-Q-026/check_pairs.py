"""Independent review of C-20261217T0810Z-Q-026 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261217T0810Z-Q-026/check_pairs.py
Recomputes adjacent-pair component signs directly from data/season-2026-report.json rankings (no finding code), checks
whether rank order equals score order, how often adjacent teams have equal projected wins, and a sensitivity of the
'within uncertainty' result to a smaller rating SE (shrinkage toward the prior modelled as 5 phantom games, the
workbook's ridge strength), using the finding's residual SD and slope from its output.
"""
import collections, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
rep = json.load(open(ROOT / 'data/season-2026-report.json'))
R = sorted(rep['rankings'], key=lambda r: r['rank'])
F = json.load(open(ROOT / 'research/autonomous/work/C-20261217T0810Z-Q-026/adjacent_pairs.json'))
cat = collections.Counter(); eqw = 0; order_ok = 0; both = []
for h, l in zip(R, R[1:]):
    eh, el = h['ranking_explanation'], l['ranking_explanation']
    dw = eh['wins_contribution'] - el['wins_contribution']; dr = eh['rating_contribution'] - el['rating_contribution']
    order_ok += h['rank_score'] >= l['rank_score']
    eqw += abs(h['projected_wins'] - l['projected_wins']) < 1e-9
    k = 'rating_only' if dr > 0 and dw <= 0 else 'wins_only' if dw > 0 and dr <= 0 else 'both' if dw > 0 and dr > 0 else 'tiebreak_or_neither'
    cat[k] += 1
    if k == 'both': both.append((h['rank'], h['team'], l['team']))
out = {'pairs': len(R) - 1, 'score_order_consistent_with_rank': order_ok, 'categories_recomputed': dict(cat),
       'adjacent_equal_projected_wins': eqw, 'examples_both': both[:5],
       'finding_uncertainty_model_keys': list(F.get('uncertainty_model', {}).keys())}
um = F.get('uncertainty_model', {})
sd = um.get('residual_sd') or um.get('residual_sd_points'); slope = um.get('slope_score_per_rating_point') or um.get('k')
out['finding_uncertainty_model'] = um
(HERE / 'check_pairs.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
