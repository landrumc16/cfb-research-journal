"""C-20261223T0008Z-Q-006-S1: evaluate the preserved 2026-12-13 CFP first-round archive (production 8a6ad600,
docs/knowledge/matchup/2026-12-13-cfp-first-round-pregame.md, sha256 735809d9...6960) against official final scores.
Forecasts are copied from the archive (lines 303, 374, 406, 437). Final scores were read 2026-12-23 on official NCAA.com
pages (schedule article and bracket); they are inputs typed here, not derived. Rules: preregistration.md (Q-006 rules).
Evaluation only (R-POST); nothing is fitted. Run: python3 -I research/autonomous/work/C-20261223T0008Z-Q-006-S1/evaluate.py
"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = [  # home, away, forecast home win prob, forecast home margin, home pts, away pts
 ('Miami (FL)', 'Texas Tech', 0.707, 6.9, 35, 33),
 ('BYU', 'Indiana', 0.516, 0.5, 31, 21),
 ('Tennessee', 'Iowa', 0.722, 7.5, 24, 25),
 ('Texas', 'Boise State', 0.932, 20.5, 44, 18)]
rows = []
for h, a, p, m, hp, ap in G:
    win = 1 if hp > ap else 0; err = (hp - ap) - m
    rows.append({'home': h, 'away': a, 'forecast_home_win_prob': p, 'forecast_home_margin': m, 'home_pts': hp, 'away_pts': ap,
                 'actual_home_margin': hp - ap, 'winner_correct': (p > 0.5) == bool(win), 'margin_error': round(err, 1),
                 'inside_80pct_range_21': abs(err) <= 21, 'brier_term': round((p - win) ** 2, 4), 'total_points': hp + ap})
brier = sum(r['brier_term'] for r in rows) / 4; inside = sum(r['inside_80pct_range_21'] for r in rows)
verdict = 'supported' if inside >= 3 and brier <= 0.25 else 'contradicted' if inside <= 1 or brier > 0.35 else 'mixed'
largest = max(rows, key=lambda r: abs(r['margin_error']))
out = {'games': rows, 'winners_correct': sum(r['winner_correct'] for r in rows), 'inside_range': inside,
       'brier': round(brier, 4), 'brier_coin_flip_reference': 0.25, 'mean_abs_margin_error': round(sum(abs(r['margin_error']) for r in rows) / 4, 2),
       'largest_abs_error_game': f"{largest['away']} at {largest['home']}", 'preregistered_verdict': verdict,
       'iowa_tennessee_total_points_vs_36_5_market': rows[2]['total_points'] - 36.5}
(HERE / 'evaluation.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
