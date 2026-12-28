"""Independent review of C-20261227T1608Z-Q-042 (desk B, 2026-12-28). Checks the forecast-to-game match independently:
(1) forecasts whose two team names (after the finding's aliases) are both 2026 FBS teams but whose game id is not a
regular-season FBS-vs-FBS game; (2) an independent count of bye-vs-normal games by rest computed separately (calendar
dates); (3) the week distribution of unmatched forecasts. No residual is computed for bye games (the finding is
suspended below 30). 2025 never opened; postseason rows not used. Run from repo root:
python3 -I research/autonomous/work/review-C-20261227T1608Z-Q-042/review.py
"""
import gzip, json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
F = json.load(open(ROOT / 'data/pregame-2026-history.json'))
ALIAS = {'Appalachian State': 'App State', 'Miami (FL)': 'Miami', 'ULM': 'UL Monroe', 'Sam Houston State': 'Sam Houston'}
rows = [r for r in json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows'] if r['season_type'] == 'regular']
fbs = {r['team'] for r in rows if r['team_fbs']}
games = {str(r['game_id']) for r in rows if r['team_fbs'] and r['opp_fbs']}
both_fbs_unmatched = [(g, f['week'], ALIAS.get(f['home'], f['home']), ALIAS.get(f['away'], f['away'])) for g, f in F.items()
                      if ALIAS.get(f['home'], f['home']) in fbs and ALIAS.get(f['away'], f['away']) in fbs and str(g) not in games]
unmatched_weeks = Counter(f['week'] for g, f in F.items() if str(g) not in games)
sched = defaultdict(list)
for r in rows:
    if r['team_fbs']: sched[r['team']].append((date.fromisoformat(r['date'][:10]), str(r['game_id'])))
rest = {}
for t, L in sched.items():
    L.sort()
    for (d0, _), (d1, gid) in zip(L, L[1:]): rest[(gid, t)] = (d1 - d0).days
cat = lambda d: None if d is None else 'short' if d < 6 else 'bye' if d >= 13 else 'normal'
pairs = Counter()
for g, f in F.items():
    if str(g) not in games: continue
    h, a = ALIAS.get(f['home'], f['home']), ALIAS.get(f['away'], f['away'])
    pairs['+'.join(sorted([str(cat(rest.get((str(g), h)))), str(cat(rest.get((str(g), a))))]))] += 1
res = {'forecasts': len(F), 'matched_fbs_vs_fbs': sum(1 for g in F if str(g) in games), 'both_teams_fbs_but_unmatched': both_fbs_unmatched,
       'unmatched_by_week': dict(sorted(unmatched_weeks.items())), 'rest_pairs_calendar_dates': dict(sorted(pairs.items()))}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
