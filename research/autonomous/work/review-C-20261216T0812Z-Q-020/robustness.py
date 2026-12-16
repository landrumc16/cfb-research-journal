"""Independent review of C-20261216T0812Z-Q-020 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261216T0812Z-Q-020/robustness.py
Rows rebuilt with the finding's own season_rows() (2025 never loaded; regular season). Checks:
(a) havoc split into its parts: top tercile of sack rate forced only, and of stuff rate forced only;
(b) continuous OLS of the third-share residual on z(offense third share), z(havoc) and their product;
(c) primary DiD with a bootstrap clustered on offense team-seasons instead of games (terciles repeat within team-seasons).
Seed 20261217, 2,000 reps.
"""
import importlib.util
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('h', ROOT / 'research/autonomous/work/C-20261216T0812Z-Q-020/havoc_schedule.py')
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]
per = {s: h.season_rows(s) for s in SEASONS}
for s, rs in per.items():
    for key in ('sack_f', 'stuff_f'):
        cut = np.percentile([r[key] for r in rs], 200 / 3)
        for r in rs: r['hi_' + key] = r[key] >= cut
    z = lambda a: (a - a.mean()) / a.std()
    hv = z(np.array([r['sack_f'] for r in rs])) + z(np.array([r['stuff_f'] for r in rs])); t3 = z(np.array([r['off_third'] for r in rs]))
    for r, a, b in zip(rs, hv, t3): r['z_hv'], r['z_t3'] = a, b
rows = [r for s in SEASONS for r in per[s]]
def did(rs, flag):
    m = lambda g, f: np.nanmean([r['r_third'] for r in rs if r['grp'] == g and r[flag] == f])
    return (m('struggling', True) - m('struggling', False)) - (m('efficient', True) - m('efficient', False))
def boot(rs, flag, cluster):
    by = defaultdict(list)
    for r in rs: by[cluster(r)].append(r)
    keys = sorted(by); rng = np.random.default_rng(20261217); B = []
    for _ in range(2000):
        B.append(did([r for i in rng.integers(0, len(keys), len(keys)) for r in by[keys[i]]], flag))
    return {'did': round(float(did(rs, flag)), 4), 'ci95': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)], 'clusters': len(keys)}
game = lambda r: (r['season'], r['gid']); teamseason = lambda r: (r['season'], r['off'])
y = np.array([r['r_third'] for r in rows]); x1 = np.array([r['z_t3'] for r in rows]); x2 = np.array([r['z_hv'] for r in rows])
b = np.linalg.lstsq(np.c_[np.ones(len(y)), x1, x2, x1 * x2], y, rcond=None)[0]
by = defaultdict(list)
for i, r in enumerate(rows): by[(r['season'], r['gid'])].append(i)
keys = sorted(by); rng = np.random.default_rng(20261217); BI = []
for _ in range(2000):
    idx = np.array([i for k in rng.integers(0, len(keys), len(keys)) for i in by[keys[k]]])
    BI.append(np.linalg.lstsq(np.c_[np.ones(len(idx)), x1[idx], x2[idx], x1[idx] * x2[idx]], y[idx], rcond=None)[0][3])
out = {'note': 'review checks (exploratory; no verdict weight)', 'offense_games': len(rows),
       'a_sack_only_havoc': boot(rows, 'hi_sack_f', game), 'a_stuff_only_havoc': boot(rows, 'hi_stuff_f', game),
       'b_continuous_interaction_per_sd2': round(float(b[3]), 5), 'b_ci95': [round(float(np.percentile(BI, q)), 5) for q in (2.5, 97.5)],
       'c_primary_teamseason_clustered': boot(rows, 'havoc', teamseason)}
(HERE / 'robustness.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
