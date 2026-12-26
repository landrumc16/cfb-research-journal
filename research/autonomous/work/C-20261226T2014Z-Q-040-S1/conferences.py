"""C-20261226T2014Z-Q-040-S1: was the 2026 rushing explosive-rate drop broad across conferences, and did drives per game
fall league-wide? Descriptive; preregistered in preregistration.md. Regular season FBS-vs-FBS rows; 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261226T2014Z-Q-040-S1/conferences.py
"""
import gzip, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = list(range(2016, 2025)) + [2026]
def load(s):
    assert s != 2025
    return [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']]
agg = {s: defaultdict(lambda: np.zeros(4)) for s in SEASONS}; teams = {s: defaultdict(set) for s in SEASONS}; tagg = {s: defaultdict(lambda: np.zeros(2)) for s in SEASONS}
for s in SEASONS:
    for r in load(s):
        o = r.get('off')
        if not o: continue
        c = r['team_conf']; teams[s][c].add(r['team'])
        agg[s][c] += [o.get('rush_expl') or 0, o.get('rush') or 0, o.get('drives') or 0, 1 if o.get('drives') else 0]
        tagg[s][r['team']] += [o.get('rush_expl') or 0, o.get('rush') or 0]
rate = lambda v: v[0] / v[1] if v[1] else None; dpg = lambda v: v[2] / v[3] if v[3] else None
def table(f):
    out = {}
    for c in sorted(teams[2026]):
        if c == 'FBS Independents' or len(teams[2026][c]) < 8: continue
        hist = [f(agg[s][c]) for s in SEASONS[:-1] if len(teams[s][c]) >= 8 and f(agg[s][c]) is not None]
        v26 = f(agg[2026][c])
        out[c] = {'teams_2026': len(teams[2026][c]), 'seasons_hist': len(hist), 'mean_2016_2024': round(float(np.mean(hist)), 4) if hist else None,
                  'min': round(float(min(hist)), 4) if hist else None, 'max': round(float(max(hist)), 4) if hist else None, '2026': round(v26, 4),
                  'below_mean': bool(hist) and v26 < np.mean(hist), 'below_min': bool(hist) and v26 < min(hist)}
    valid = [v for v in out.values() if v['seasons_hist']]
    return out, round(sum(v['below_mean'] for v in valid) / len(valid), 3), sum(v['below_min'] for v in valid), len(valid)
rx, S, rx_min, n = table(rate); dr, Sd, dr_min, nd = table(dpg)
both = sorted(set(tagg[2024]) & set(tagg[2026])); fell = sum(rate(tagg[2026][t]) < rate(tagg[2024][t]) for t in both)
p = 2 * sum(math.comb(len(both), k) for k in range(0, min(fell, len(both) - fell) + 1)) / 2 ** len(both)
indep = {s: rate(agg[s]['FBS Independents']) for s in SEASONS if agg[s]['FBS Independents'][1]}
out = {'primary_rush_explosive': {'conferences': n, 'share_below_own_mean': S, 'n_below_own_min': rx_min, 'table': rx},
       'preregistered_verdict': 'supported' if S >= 0.75 else 'contradicted' if S <= 0.50 else 'inconclusive',
       'secondary': {'a_drives_per_game': {'conferences': nd, 'share_below_own_mean': Sd, 'n_below_own_min': dr_min, 'table': dr},
                     'b_within_team_2024_to_2026': {'teams': len(both), 'fell': fell, 'share_fell': round(fell / len(both), 3), 'sign_test_p': round(min(1.0, p), 5)},
                     'independents_rush_explosive_by_season': {s: round(v, 4) for s, v in indep.items()},
                     'league_rush_explosive_by_season': {s: round(rate(sum(agg[s].values())), 4) for s in SEASONS}}}
(HERE / 'conferences.json').write_text(json.dumps(out, indent=1, default=float) + '\n'); print(json.dumps(out, indent=1, default=float))
