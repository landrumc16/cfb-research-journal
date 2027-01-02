"""Desk A review checks for C-20270101T2007Z-Q-066: (1) Spearman rho using the early cross-conference share instead of
the count; (2) rho after removing a linear season trend from both series; (3) rho of the count with weeks 5-8 mean
absolute margin (closer games raise Brier mechanically). Reads links.json and research/v8/team-games via games().
2025 never loaded. Run from repo root: python3 -I research/autonomous/work/review-C-20270101T2007Z-Q-066/review_checks.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g); games = g['games']
def rank(v):
    v = np.asarray(v, float); o = np.argsort(v, kind='stable'); r = np.empty(len(v)); r[o] = np.arange(len(v))
    for u in np.unique(v): r[v == u] = r[v == u].mean()
    return r
sp = lambda x, y: round(float(np.corrcoef(rank(x), rank(y))[0, 1]), 4)
by = json.loads((ROOT / 'research/autonomous/work/C-20270101T2007Z-Q-066/links.json').read_text())['by_season']
FULL = [s for s in list(range(2016, 2025)) + [2026] if s != 2020]
L = np.array([by[str(s)]['early_cross'] for s in FULL], float); Sh = np.array([by[str(s)]['early_cross_share'] for s in FULL])
B = np.array([by[str(s)]['brier_w5_8'] for s in FULL]); yr = np.array(FULL, float)
detr = lambda v: v - np.polyval(np.polyfit(yr, v, 1), yr)
mam = []
for s in FULL:
    assert s != 2025
    mam.append(float(np.mean([abs(x['margin']) for x in games(s) if 5 <= x['week'] <= 8 and x['margin'] != 0])))
mam = np.array(mam)
out = {'rho_share_brier': sp(Sh, B), 'rho_count_brier': sp(L, B),
       'rho_count_brier_detrended': sp(detr(L), detr(B)), 'pearson_count_brier_detrended': round(float(np.corrcoef(detr(L), detr(B))[0, 1]), 4),
       'rho_year_count': sp(yr, L), 'rho_year_brier': sp(yr, B),
       'mean_abs_margin_w5_8': dict(zip(FULL, [round(v, 3) for v in mam])), 'rho_count_mean_abs_margin_w5_8': sp(L, mam),
       'rho_brier_mean_abs_margin_w5_8': sp(B, mam)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
