"""Independent review checks for C-20261226T2014Z-Q-040-S1 (not part of the finding).
1. Consistency: league yards per rush (off.rush_yds / off.rush) and rush stuff rate (off.rush_stuff / off.rush) by
   season, to see whether the 2026 drop in 10+ yard runs comes with lower rushing output generally.
2. Timing: 2026 rushing explosive rate in weeks 1-7 vs 8-14, against the same split pooled over 2016-2024.
3. Team-level paired change 2024 -> 2026 in rushing explosive rate (mean, team bootstrap CI, 2,000 reps, seed 20261227).
Regular season, FBS vs FBS rows; 2025 never opened.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261226T2014Z-Q-040-S1/review_checks.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
def load(s):
    assert s != 2025
    return [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs'] and r.get('off') and r['off'].get('rush')]
S = list(range(2016, 2025)) + [2026]; D = {s: load(s) for s in S}
rate = lambda R, k: sum(r['off'][k] for r in R) / sum(r['off']['rush'] for r in R)
league = {s: {'yards_per_rush': round(rate(D[s], 'rush_yds'), 3), 'stuff_rate': round(rate(D[s], 'rush_stuff'), 4), 'expl_rate': round(rate(D[s], 'rush_expl'), 4)} for s in S}
split = {s: {'weeks_1_7': round(rate([r for r in D[s] if r['week'] <= 7], 'rush_expl'), 4), 'weeks_8_14': round(rate([r for r in D[s] if 8 <= r['week'] <= 14], 'rush_expl'), 4)} for s in S}
def team_rates(R):
    a = defaultdict(lambda: [0, 0])
    for r in R: a[r['team']][0] += r['off']['rush_expl']; a[r['team']][1] += r['off']['rush']
    return {t: x / n for t, (x, n) in a.items() if n >= 100}
t24, t26 = team_rates(D[2024]), team_rates(D[2026]); common = sorted(set(t24) & set(t26))
d = np.array([t26[t] - t24[t] for t in common]); rng = np.random.default_rng(20261227)
B = [rng.choice(d, len(d)).mean() for _ in range(2000)]
out = {'league_by_season': league, 'expl_rate_by_half_season': split,
       'team_paired_2024_to_2026': {'teams': len(common), 'mean_change': round(float(d.mean()), 4), 'ci95': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)], 'share_lower': round(float((d < 0).mean()), 3)}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
