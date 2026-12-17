"""Post-hoc (after the preregistered result; no verdict weight). For each team, how many places down the 2026 ranking
must the comparison team be before the score difference exceeds 1.96 x SE (same uncertainty approximation as
adjacent_pairs.py)? Reported for all teams and the top 25.
Run: python3 -I research/autonomous/work/C-20261217T0810Z-Q-026/posthoc_rank_gap.py
"""
import importlib.util, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / 'adjacent_pairs.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
d = json.load(open(m.ROOT / 'data/season-2026-report.json')); rk = sorted(d['rankings'], key=lambda r: r['rank'])
u = json.load(open(HERE / 'adjacent_pairs.json'))['uncertainty_model']
team = {r['team']: r for r in rk}; n = {}
for g in d['schedule']:
    if g.get('completed') and g['home'] in team and g['away'] in team:
        n[g['home']] = n.get(g['home'], 0) + 1; n[g['away']] = n.get(g['away'], 0) + 1
s, k = u['residual_sd_points'], u['rating_contribution_per_rating_point']
gaps = []
for i, h in enumerate(rk):
    for j in range(i + 1, len(rk)):
        l = rk[j]; sed = k * np.sqrt(s ** 2 / n[h['team']] + s ** 2 / n[l['team']])
        if h['rank_score'] - l['rank_score'] > 1.96 * sed:
            gaps.append(j - i); break
    else:
        gaps.append(None)
top = [g for g in gaps[:25] if g is not None]; allg = [g for g in gaps if g is not None]
out = {'note': 'post-hoc', 'places_needed_median_all': float(np.median(allg)), 'places_needed_median_top25': float(np.median(top)),
       'places_needed_range_top25': [min(top), max(top)], 'teams_with_no_clear_team_below': sum(g is None for g in gaps),
       'top10': {rk[i]['team']: gaps[i] for i in range(10)}}
(HERE / 'posthoc_rank_gap.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
