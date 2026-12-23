"""Independent review checks for C-20261223T0408Z-Q-020-S1 (not part of the finding).
1. Every nested key path in data/knowledge/acquired/advanced_stats-YYYY.json for 2014-2024 (2025 not opened),
   searched for down-related names (standard, passing, down, rushing/passing splits).
2. Every nested key path in v8 team-game rows for 2016-2024 and 2026 (2025 not opened), same search.
3. Filesystem search for play-level snapshot files.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261223T0408Z-Q-020-S1/review_checks.py
"""
import gzip, json, os, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
PAT = re.compile(r'down|standard|passing_?d|ytg|to_?go|distance', re.I)
def paths(o, p='', out=None):
    out = set() if out is None else out
    if isinstance(o, dict):
        for k, v in o.items(): out.add(p + k); paths(v, p + k + '.', out)
    elif isinstance(o, list):
        for v in o[:50]: paths(v, p + '[].', out)
    return out
adv = {}
for y in range(2014, 2025):
    ks = paths(json.loads((ROOT / f'data/knowledge/acquired/advanced_stats-{y}.json').read_text()))
    adv[y] = {'key_paths': len(ks), 'down_like': sorted({re.sub(r'^.*?\.(offense|defense)\.', r'\1.', k) for k in ks if PAT.search(k.split('.')[-1])})}
tg = {}
for y in list(range(2016, 2025)) + [2026]:
    rows = json.load(gzip.open(ROOT / f'research/v8/team-games/{y}.json.gz'))
    ks = set()
    for r in rows: paths(r, '', ks)
    tg[y] = sorted(k for k in ks if PAT.search(k.split('.')[-1]))
snap = []
for base in ('/home', '/root', '/tmp', '/opt', '/srv', '/mnt'):
    for dp, dn, fn in os.walk(base):
        if '/.git' in dp or 'site-packages' in dp: continue
        snap += [os.path.join(dp, f) for f in fn if f.startswith(('plays-', 'drives-'))]
out = {'advanced_stats_down_like_keys': adv, 'team_game_down_like_keys': tg, 'play_or_drive_snapshot_files': snap}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1)[:3000])
