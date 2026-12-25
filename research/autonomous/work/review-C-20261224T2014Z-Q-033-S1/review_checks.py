"""Independent review checks for C-20261224T2014Z-Q-033-S1 (not part of the finding).
1. Recount, from the 82 selected games, how many have both offenses with late_plays >= k for k = 1, 3, 5.
2. Search every nested key of the v8 team-game rows (2016-2024, 2026; 2025 not opened) and of challenger-features
   records for quarter, half or line-score fields that could measure where in a game the margin arose.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261224T2014Z-Q-033-S1/review_checks.py
"""
import gzip, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]
assert '.write_text(' not in code
code = code.replace("'home': r['home'], 'away': r['away'],", "'home': r['home'], 'away': r['away'], 'gid': str(r['game_id']),", 1)
assert "'gid'" in code
g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
rows, select, tg = g['rows'], g['select'], g['tg']
sel = select(rows)
counts = {}
for k in (1, 3, 5):
    n = 0
    for i, sg, _, _ in sel:
        r = rows[i]; gid = r['gid']
        h, a = tg[(r['s'], gid, r['home'])], tg[(r['s'], gid, r['away'])]
        n += int(h['off'].get('late_plays', 0) >= k and a['off'].get('late_plays', 0) >= k)
    counts[f'both_late_plays_ge_{k}'] = n
PAT = re.compile(r'quarter|half|^q[1-4]|_q[1-4]|line_?score|period|h1|h2|first_half|second_half', re.I)
def keys(o, p='', out=None):
    out = set() if out is None else out
    if isinstance(o, dict):
        for k, v in o.items(): out.add(p + k); keys(v, p + k + '.', out)
    return out
tgk = set()
for s in list(range(2016, 2025)) + [2026]:
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'][:400]: keys(r, '', tgk)
fk = set()
for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records'][:400]: keys(r, '', fk)
out = {'selected_games': len(sel), 'late_counts': counts,
       'team_game_quarter_like_keys': sorted(k for k in tgk if PAT.search(k.split('.')[-1])),
       'feature_quarter_like_keys': sorted(k for k in fk if PAT.search(k.split('.')[-1]))}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
