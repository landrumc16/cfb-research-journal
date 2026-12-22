"""Independent review of C-20261222T0011Z-Q-013-S1 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261222T0011Z-Q-013-S1/clustered.py
Same rows and decile groups as the finding (its own code path via Q-013's season_rows), but the bootstrap resamples
offense team-seasons (and, separately, defense team-seasons) instead of games, because a few programs fill the extreme
deciles in many games. Also reports how many distinct offense team-seasons and teams fill each decile cell. Seed 20261223.
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q13', ROOT / 'research/autonomous/work/C-20261216T0408Z-Q-013/sack_clash.py')
q13 = importlib.util.module_from_spec(spec); spec.loader.exec_module(q13)
rows = []
for s in q13.SEASONS:
    rs = q13.season_rows(s)
    ds = np.array([r['db_share'] for r in rs]); sk = np.array([r['sack_rate'] for r in rs])
    lo, hi = np.percentile(ds, [10, 90]); skhi = np.percentile(sk, 90)
    for r in rs:
        r['d_style'] = 'pass' if r['db_share'] >= hi else 'run' if r['db_share'] <= lo else 'mid'; r['d_hisack'] = bool(r['sack_rate'] >= skhi)
    rows += rs
def did(rs):
    mm = lambda st, hs: np.nanmean([r['resid_sr'] for r in rs if r['d_style'] == st and r['d_hisack'] == hs])
    return (mm('pass', True) - mm('pass', False)) - (mm('run', True) - mm('run', False))
def boot(key):
    by = defaultdict(list)
    for r in rows: by[key(r)].append(r)
    keys = sorted(by); rng = np.random.default_rng(20261223); B = []
    for _ in range(2000): B.append(did([r for i in rng.integers(0, len(keys), len(keys)) for r in by[keys[i]]]))
    return [round(float(np.nanpercentile(B, q)), 4) for q in (2.5, 97.5)], len(keys)
cell = lambda st, hs: [r for r in rows if r['d_style'] == st and r['d_hisack'] == hs]
out = {'did': round(float(did(rows)), 4), 'rows': len(rows),
       'ci_offense_teamseason_clusters': boot(lambda r: (r['season'], r['off'])),
       'ci_defense_teamseason_clusters': boot(lambda r: (r['season'], r['def'])),
       'cells': {f'{st}_{"hisack" if hs else "other"}': {'games': len(cell(st, hs)), 'offense_team_seasons': len({(r['season'], r['off']) for r in cell(st, hs)}),
                 'offense_teams': len({r['off'] for r in cell(st, hs)})} for st in ('pass', 'run') for hs in (True, False)}}
(HERE / 'clustered.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
