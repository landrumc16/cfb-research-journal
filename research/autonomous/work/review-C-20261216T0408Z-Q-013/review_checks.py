"""Independent review checks for C-20261216T0408Z-Q-013 (not part of the finding).
 1. Later-season games only (kickoff after each season's median eligible date): steadier season-to-date profiles,
    so tercile misclassification noise (which biases a DiD toward zero) is smaller.
 2. Leave-one-season-out range of the success-rate DiD.
 3. Quintile extremes: top vs bottom quintile of dropback share, top quintile of sack rate vs the rest.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261216T0408Z-Q-013/review_checks.py
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261216T0408Z-Q-013/sack_clash.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
import gzip
rows = []
for s in m.SEASONS:
    rs = m.season_rows(s)
    dates = {r['game_id']: r['date'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']}
    for r in rs:
        r['date'] = dates[r['game_id']]
    med = np.median([np.datetime64(r['date'][:10]) .astype('int64') for r in rs])
    for r in rs:
        r['late'] = np.datetime64(r['date'][:10]).astype('int64') > med
    # quintiles within season
    ds = np.array([r['db_share'] for r in rs]); sk = np.array([r['sack_rate'] for r in rs])
    q1, q4 = np.percentile(ds, [20, 80]); sq = np.percentile(sk, 80)
    for r in rs:
        r['q_style'] = 'pass' if r['db_share'] >= q4 else 'run' if r['db_share'] <= q1 else 'mid'
        r['q_hisack'] = r['sack_rate'] >= sq
    rows += rs
by = defaultdict(list)
for r in rows:
    by[(r['season'], r['game_id'])].append(r)
def boot(sub, f, seed=20261216):
    keys = sorted({(r['season'], r['game_id']) for r in sub}); g = defaultdict(list)
    for r in sub:
        g[(r['season'], r['game_id'])].append(r)
    rng = np.random.default_rng(seed); B = []
    for _ in range(2000):
        B.append(f([r for i in rng.integers(0, len(keys), len(keys)) for r in g[keys[i]]]))
    return {'n_offense_games': len(sub), 'did': round(float(f(sub)), 4), 'ci95': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]}
def did_q(rs):
    mm = lambda st, hs: np.mean([r['resid_sr'] for r in rs if r['q_style'] == st and r['q_hisack'] == hs])
    return (mm('pass', True) - mm('pass', False)) - (mm('run', True) - mm('run', False))
out = {'later_season_terciles': boot([r for r in rows if r['late']], lambda rs: m.did(rs, 'resid_sr')),
       'quintile_extremes_all': boot(rows, did_q),
       'leave_one_season_out': {str(s): round(float(m.did([r for r in rows if r['season'] != s], 'resid_sr')), 4) for s in m.SEASONS}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
