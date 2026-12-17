"""Independent review check for C-20261216T2008Z-Q-024 (not part of the finding).
Builds an independent results-only target from research/v8/team-games 2026 (regular season through Dec 6, including
conference championship games; FBS vs FBS; postseason excluded): least-squares margin rating, margin = r_home - r_away
+ h * home, small ridge 0.01, centred. Re-runs the finding's calibration and error regression (its own analyse()) on
this target. Reads the same PreseasonPrior fields as the finding; loads no 2025 game data.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261216T2008Z-Q-024/review_checks.py
"""
import gzip, importlib.util, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', ROOT / 'research/autonomous/work/C-20261216T2008Z-Q-024/prior_accuracy.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
pri, res, _, _ = m.load()
rows = [r for r in json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows']
        if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
seen, games = set(), []
for r in rows:
    if r['game_id'] in seen: continue
    seen.add(r['game_id']); games.append(r)
ALIAS = {'Miami': 'Miami (FL)', 'App State': 'Appalachian State', 'UL Monroe': 'ULM', 'Sam Houston': 'Sam Houston State'}
nm = lambda t: ALIAS.get(t, t)
teams = sorted({nm(g['team']) for g in games} | {nm(g['opp']) for g in games}); ix = {t: i for i, t in enumerate(teams)}
X = np.zeros((len(games), len(teams) + 1)); y = np.zeros(len(games))
for k, g in enumerate(games):
    X[k, ix[nm(g['team'])]] = 1; X[k, ix[nm(g['opp'])]] = -1
    X[k, -1] = {'home': 1, 'away': -1}.get(g.get('site'), 0); y[k] = g['pf'] - g['pa']
b = np.linalg.solve(X.T @ X + 0.01 * np.eye(X.shape[1]), X.T @ y)
rt = b[:-1] - b[:-1].mean(); tgt = {t: float(rt[ix[t]]) for t in teams}
unmatched_prior = sorted(t for t in pri if t not in tgt)
out = {'games': len(games), 'last_game_date': max(g['date'][:10] for g in games), 'home_edge': round(float(b[-1]), 2),
       'prior_teams_without_target': unmatched_prior,
       'corr_with_workbook_results_only': round(float(np.corrcoef([tgt[t] for t in res if t in tgt], [res[t] for t in res if t in tgt])[0, 1]), 3),
       'independent_target': m.analyse(pri, tgt)}
out['independent_target'].pop('largest_errors', None)
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
