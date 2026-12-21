"""Independent review of C-20261221T0810Z-Q-004-S1 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261221T0810Z-Q-004-S1/alt_defense.py
Replaces the finding's defensive measure (opponent-adjusted points per drive allowed) with opponent-adjusted success rate
allowed from a per-season additive model of game success rate (league + offense team - defense opponent; no drive
fields), as a within-season percentile (higher = better defense), and re-runs the finding's own main() unchanged
otherwise (same starts, windows, survival models, bootstrap, seed). Output is written to this review folder, not the
finding's. Regular season 2016-2024 only (the finding's patched loader); 2025 never loaded.
"""
import gzip, importlib.util, json, shutil
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261221T0810Z-Q-004-S1/defense_selection.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def sr_def_table(season):
    rows = [r for r in m.ps.load(season) if r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays') and r.get('off') and r['off'].get('plays')]
    teams = sorted({r['team'] for r in rows} | {r['opp'] for r in rows}); ix = {t: i for i, t in enumerate(teams)}; T = len(teams)
    X = np.zeros((len(rows), 2 * T)); y = np.zeros(len(rows)); n = {}
    for k, r in enumerate(rows):
        X[k, ix[r['team']]] = 1; X[k, T + ix[r['opp']]] = 1; y[k] = r['off']['succ'] / r['off']['plays']; n[r['opp']] = n.get(r['opp'], 0) + 1
    A = np.c_[np.ones(len(rows)), X]; reg = 1e-6 * np.eye(A.shape[1]); reg[0, 0] = 0
    b = np.linalg.solve(A.T @ A + reg, A.T @ y); d = b[T + 1:] - b[T + 1:].mean()
    adj = {t: d[ix[t]] for t in teams if n.get(t, 0) >= 6}   # success rate allowed above average (lower = better)
    vals = list(adj.values())
    return {m.q4.canon(t): 100 - round(100 * sum(v < x for v in vals) / (len(vals) - 1)) for t, x in adj.items()}
m.def_table = sr_def_table; m.HERE = HERE
doc = m.main()
src = HERE / 'defense_selection.json'; dst = HERE / 'alt_defense.json'; shutil.move(src, dst)
p4 = doc['table']['ppd_adj']['year4']
print(json.dumps({'defense_measure': 'opponent-adjusted success rate allowed (no drive fields)', 'n_starts': doc['n_starts'], 'n_lasted': doc['n_lasted'],
                  'rho_def': doc['rho_def'], 'selection_coefs_def_model': doc['selection_coefs_standardized']['def_model'],
                  'ppd_year4': p4, 'verdict_under_same_rule': doc['preregistered_verdict']}, indent=1))
