"""Independent review checks for C-20261222T2008Z-Q-018-S2 (not part of the finding).
1. Lists every key (nested) in the 2024 v8 team-game rows to confirm no start-position field.
2. Searches the whole filesystem (not only the checkout) for play- or drive-level snapshot files.
3. Reads the special-teams play receipt to record where play-level data was drawn from.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261222T2008Z-Q-018-S2/review_checks.py
"""
import gzip, json, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
rows = json.load(gzip.open(ROOT / 'research/v8/team-games/2024.json.gz'))
rows = rows if isinstance(rows, list) else rows.get('rows', rows.get('games', []))
keys = set()
def walk(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items(): keys.add(p + k); walk(v, p + k + '.')
for r in rows: walk(r)
hits = []
for base in ('/home', '/root', '/tmp', '/opt', '/srv', '/data', '/mnt'):
    for dp, dn, fn in os.walk(base):
        if '/.git' in dp or 'site-packages' in dp or '/proc' in dp: continue
        hits += [os.path.join(dp, f) for f in fn if f.startswith(('plays-', 'drives-')) or f.startswith(('plays.', 'drives.'))]
rc = json.loads((ROOT / 'data/knowledge/acquired/special_teams_plays-receipt.json').read_text())
out = {'team_game_rows_2024': len(rows), 'team_game_keys': sorted(keys),
       'position_like_keys': sorted(k for k in keys if any(s in k.lower() for s in ('yard', 'start', 'field', 'ytg', 'goal'))),
       'play_or_drive_snapshot_files_found': sorted(hits),
       'special_teams_receipt': {'approval': rc.get('approval'), 'input_files': len(rc.get('inputs_sha256', {})),
                                 'input_example': sorted(rc.get('inputs_sha256', {}))[:1]}}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'team_game_keys'}, indent=1))
