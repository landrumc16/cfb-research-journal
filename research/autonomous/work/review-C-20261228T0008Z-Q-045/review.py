"""Independent review of C-20261228T0008Z-Q-045 (desk B, 2026-12-28). Imports the finding's code (not its output step).
Checks: (1) team coverage: FBS teams in team-games with no special-teams row, per season; (2) margin per game from
FBS-vs-FBS games only (FCS games excluded), recomputing A and SD of margin; (3) the 2026 margin-SD ranking under that
variant. Regular season; 2025 never opened. Run from repo root:
python3 -I research/autonomous/work/review-C-20261228T0008Z-Q-045/review.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0008Z-Q-045/st_share.py'
code = src.read_text().split('\nT = {s: table(s)')[0]; assert "(HERE / 'st_share.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
S, stats, season = g['S'], g['stats'], g['g']['season']
res = {'coverage': {}, 'fbs_only': {}}
for s in S:
    st = season(s)[0]; m = defaultdict(list); fbs = set()
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r['season_type'] == 'regular' and r['team_fbs']:
            fbs.add(r['team'])
            if r['opp_fbs']: m[r['team']].append(r['pf'] - r['pa'])
    res['coverage'][s] = {'fbs_teams': len(fbs), 'missing_special_teams': sorted(fbs - set(st))}
    T = [(d['fg_poe'], d['ret_td'], float(np.mean(m[t]))) for t, d in st.items() if m.get(t)]
    v = stats(T); res['fbs_only'][s] = {'A_share': round(v['A_share'], 4), 'sd_margin': round(v['sd_margin'], 2)}
ref = [res['fbs_only'][s]['A_share'] for s in S[:-1]]; sd = [res['fbs_only'][s]['sd_margin'] for s in S[:-1]]
res['fbs_only_summary'] = {'A_2026': res['fbs_only'][2026]['A_share'], 'A_range_2016_2024': [min(ref), max(ref)],
                           'sd_margin_2026': res['fbs_only'][2026]['sd_margin'], 'sd_margin_range_2016_2024': [min(sd), max(sd)]}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
