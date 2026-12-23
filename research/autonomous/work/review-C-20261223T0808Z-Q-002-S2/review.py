"""Independent review of C-20261223T0808Z-Q-002-S2 (desk B, 2026-12-23). Rebuilds the finding's rows by importing its
script, then (1) lists the INS cases, (2) adds the two-seasons-prior ppd percentile as a control for a depressed
prior year, (3) leave-one-target-season-out estimates of D, (4) drops INS_late cases (coach gone only before the
bowl). Regular season only; 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261223T0808Z-Q-002-S2/review.py
"""
import importlib.util, io, json, contextlib
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T0808Z-Q-002-S2/interim.py'
# load the finding's code without letting it overwrite its own output
code = src.read_text().replace("(HERE / 'interim.json').write_text(json.dumps(out, indent=1) + '\\n'); print(json.dumps(out, indent=1))", "")
assert code != src.read_text()
g = {'__file__': str(src), '__name__': 'finding'}
exec(compile(code, str(src), 'exec'), g)
rows, block, tables = g['rows'], g['block'], g['tables']
res = {'reproduced_primary': g['prim'], 'n_rows': len(rows)}
res['INS_cases'] = sorted([(r['team'], r['season'], 'late' if r['INS_late'] else 'mid') for r in rows if r['INS']], key=lambda x: (x[1], x[0]))
res['n_INS_by_season'] = {s: sum(r['INS'] for r in rows if r['season'] == s) for s in sorted({r['season'] for r in rows})}
res['n_OFF_by_season'] = {s: sum(r['OFF'] for r in rows if r['season'] == s) for s in sorted({r['season'] for r in rows})}
# (2) two-seasons-prior control (target 2017 needs 2015, not in tables -> those rows dropped)
r2 = []
for r in rows:
    t2 = tables.get(r['season'] - 2, {}).get(r['team'])
    if t2 and t2.get('ppd_adj_pct') is not None: r2.append(r | {'ppd_prev2': t2['ppd_adj_pct']})
res['two_prior_control'] = {'n': len(r2), 'n_INS': sum(r['INS'] for r in r2), 'n_OFF': sum(r['OFF'] for r in r2),
                            'same_rows_no_control': block(r2)['D_INS_minus_OFF'], 'with_control': block(r2, extra=('ppd_prev2',))['D_INS_minus_OFF']}
# (3) leave one target season out
res['leave_one_season_out_D'] = {s: block([r for r in rows if r['season'] != s])['D_INS_minus_OFF']['coef'] for s in sorted({r['season'] for r in rows})}
# (4) mid-season splits only vs OFF
mid = [r for r in rows if not r['INS_late']]
res['mid_only_vs_OFF'] = {'n_INS': sum(r['INS'] for r in mid), 'D': block(mid)['D_INS_minus_OFF']}
res['mean_prior_ppd_pct_by_group'] = {k: round(float(np.mean([r['ppd_prev'] for r in rows if r[k]])), 1) for k in ('INS_late', 'INS_mid', 'OFF')}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: v for k, v in res.items() if k != 'INS_cases'}, indent=1))
