"""C-20261223T0408Z-Q-020-S1: does retained repository data hold play-level or drive-level down and distance for
2016-2026? Inventory only. Scans every retained JSON / JSON.gz under research/ and data/ (journal plus production
overlay; research/autonomous/ excluded; files named for 2025 listed, not opened) for play-level down/distance keys
(down, distance, yardsToGo, yards_to_go, firstDowns-by-down splits such as first_down/second_down success), and for
team-game early-down splits. Records files, matched keys and season coverage. Run from the repository root:
    python3 -I research/autonomous/work/C-20261223T0408Z-Q-020-S1/down_inventory.py
"""
import gzip, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
PAT = re.compile(r'"((?:down|distance|yards_?to_?go|yardstogo|togo|play_?type|playtype|first_?down|second_?down|early_?down|standard_?downs?|passing_?downs?)[A-Za-z_]*)"\s*:', re.I)
hits, opened, skipped = {}, 0, 0
for p in sorted(list(ROOT.glob('research/**/*.json')) + list(ROOT.glob('research/**/*.json.gz')) + list(ROOT.glob('data/**/*.json')) + list(ROOT.glob('data/**/*.json.gz'))):
    rel = str(p.relative_to(ROOT))
    if rel.startswith('research/autonomous/'): continue
    if '2025' in p.name: skipped += 1; continue
    try: raw = gzip.open(p).read() if p.suffix == '.gz' else p.read_bytes()
    except Exception: continue
    opened += 1
    keys = sorted(set(m.group(1) for m in PAT.finditer(raw[:20_000_000].decode('utf-8', 'ignore'))))
    if keys: hits[rel] = {'keys': keys[:15], 'sha256': hashlib.sha256(raw).hexdigest()}
tg = json.load(gzip.open(ROOT / 'research/v8/team-games/2024.json.gz'))['rows'][0]
out = {'note': 'inventory only; 2025-named files not opened', 'files_opened': opened, 'files_2025_not_opened': skipped,
       'files_with_down_or_distance_keys': hits, 'team_game_off_fields_2024_sample': sorted((tg.get('off') or {}).keys())}
(HERE / 'down_inventory.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({'files_opened': opened, 'hits': {k: v['keys'] for k, v in hits.items()}, 'team_game_off_fields': out['team_game_off_fields_2024_sample']}, indent=1))
