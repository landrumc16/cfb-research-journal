"""Independent review of C-20261226T1608Z-Q-040 (desk B, 2026-12-27). Imports the finding's load() and metrics() (not
its output step). Contrary checks: (1) restrict every season to weeks 1-14, matching 2026's coverage; (2) composition:
teams in FBS in all of 2016-2024 and 2026, games among them only; (3) within-team 2024 to 2026 changes in points per
game. Regular season FBS-vs-FBS rows; 2025 never opened. Run from repo root:
python3 -I research/autonomous/work/review-C-20261226T1608Z-Q-040/review.py
"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261226T1608Z-Q-040/environment.py'
code = src.read_text().split('\ndata = {s: load(s)')[0]; assert "(HERE / 'environment.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
load, metrics, SEASONS = g['load'], g['metrics'], g['SEASONS']
data = {s: load(s) for s in SEASONS}
def compare(sub):
    val = {s: metrics(sub[s]) for s in SEASONS}; out = {}
    for k in val[2026]:
        ref = [val[s][k] for s in SEASONS if s != 2026]
        out[k] = {'2026': round(val[2026][k], 4), 'range_2016_2024': [round(min(ref), 4), round(max(ref), 4)], 'outside': not (min(ref) <= val[2026][k] <= max(ref))}
    return out, sum(v['outside'] for v in out.values())
w14 = {s: [r for r in data[s] if r['week'] <= 14] for s in SEASONS}
stable = set.intersection(*[{r['team'] for r in data[s]} for s in SEASONS])
st = {s: [r for r in data[s] if r['team'] in stable and r['opp'] in stable] for s in SEASONS}
res = {}
res['weeks_1_14_all_seasons'], res['n_outside_weeks_1_14'] = compare(w14)
res['stable_teams'], res['n_outside_stable_teams'] = compare(st); res['n_stable_teams'] = len(stable)
ppg = lambda s: {t: np.mean([r['pf'] for r in data[s] if r['team'] == t]) for t in {r['team'] for r in data[s]}}
a, b = ppg(2024), ppg(2026); both = sorted(set(a) & set(b)); d = np.array([b[t] - a[t] for t in both])
res['within_team_ppg_2024_to_2026'] = {'teams': len(both), 'mean_change': round(float(d.mean()), 2), 'share_fell': round(float((d < 0).mean()), 3)}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
