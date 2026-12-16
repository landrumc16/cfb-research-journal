"""Independent review checks for C-20261215T2010Z-Q-018 (not part of the finding).
 1. Join completeness: authentic forecasts left without team rows, and whether those games are regular-season
    FBS-vs-FBS games in the 2026 team-game file under another name.
 2. Leave-one-week-out: unique R^2 ranking with each week 10-14 removed.
 3. Game-script check: the same decomposition in games decided by 16 points or fewer (less garbage-time and
    trailing-team passing), descriptive.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261215T2010Z-Q-018/review_checks.py
"""
import gzip, importlib.util, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261215T2010Z-Q-018/miss_units.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
games, drop = m.load(); X = m.design(games); n = len(games)
pred = np.array([g['pred'] for g in games]); act = np.array([g['actual'] for g in games]); miss = act - pred
out = {'games': n, 'dropped': drop}
# 1 join completeness
fc = json.load(open(ROOT / 'data/pregame-2026-history.json'))
rows = json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows']
by = {}
for r in rows:
    by.setdefault(str(r['game_id']), []).append(r)
unmatched = []
for gid, f in fc.items():
    if f.get('source') != 'generated_before_kickoff' or not f.get('scheduled_kickoff_at') or \
            m.ts(f['forecast_recorded_at']) >= m.ts(f['scheduled_kickoff_at']):
        continue
    rs = by.get(str(gid), [])
    names = {m.ALIAS.get(r['team'], r['team']) for r in rs}
    if rs and not ({f['home'], f['away']} <= names):
        unmatched.append({'game_id': gid, 'forecast': [f['home'], f['away']], 'rows': sorted(r['team'] for r in rs),
                          'regular_fbs': all(r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') for r in rs)})
out['authentic_with_rows_but_name_mismatch'] = unmatched
nr = [gid for gid, f in fc.items() if str(gid) not in by]
out['forecasts_with_no_team_rows_at_all'] = len(nr)
out['no_row_forecast_weeks'] = sorted({fc[g].get('week') for g in nr if fc[g].get('week') is not None}, key=str)[:30]
# 2 leave-one-week-out, 3 competitive games
def decomp(idx):
    full, uq, _, _, _ = m.fit(np.array(idx), X, pred, miss)
    return {'n': len(idx), 'r2_full': round(full, 3), 'unique': {u: round(v, 3) for u, v in uq.items()},
            'first': max(uq, key=uq.get)}
weeks = sorted({g['week'] for g in games})
out['leave_one_week_out'] = {str(w): decomp([i for i, g in enumerate(games) if g['week'] != w]) for w in weeks}
out['games_decided_by_16_or_fewer'] = decomp([i for i in range(n) if abs(act[i]) <= 16])
out['games_decided_by_17_or_more'] = decomp([i for i in range(n) if abs(act[i]) > 16])
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
