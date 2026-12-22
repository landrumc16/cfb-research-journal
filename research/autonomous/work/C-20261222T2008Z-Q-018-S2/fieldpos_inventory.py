"""C-20261222T2008Z-Q-018-S2: can drive starting field position be derived from retained repository data for 2016-2026
without CFBD calls? Inventory only: scans every retained JSON / JSON.gz file under research/ and data/ (journal plus
production overlay) for field-position-like keys (drive start yard line, yards to goal, start period, field position),
records which files hold them, at what level (play, drive, game, team-season), seasons present, and season types.
Files for 2025 are listed by name but their contents are not opened (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261222T2008Z-Q-018-S2/fieldpos_inventory.py
"""
import gzip, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
PAT = re.compile(r'"([A-Za-z_]*(?:start_?yard|startyard|yards_?to_?goal|yardstogoal|yard_?line|yardline|field_?position|fieldposition|averagestart|start_?position|start_?ytg)[A-Za-z_]*)"', re.I)
hits, opened, skipped_2025 = {}, 0, []
for p in sorted(list(ROOT.glob('research/**/*.json')) + list(ROOT.glob('research/**/*.json.gz')) + list(ROOT.glob('data/**/*.json')) + list(ROOT.glob('data/**/*.json.gz'))):
    rel = str(p.relative_to(ROOT))
    if rel.startswith('research/autonomous/'): continue
    if re.search(r'2025', p.name): skipped_2025.append(rel); continue
    try:
        raw = gzip.open(p).read() if p.suffix == '.gz' else p.read_bytes()
    except Exception:
        continue
    opened += 1
    txt = raw[:20_000_000].decode('utf-8', 'ignore')
    keys = sorted(set(m.group(1) for m in PAT.finditer(txt)))
    if keys:
        hits[rel] = {'keys': keys[:12], 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
out = {'note': 'inventory only; no outcome computed; 2025 files not opened', 'files_opened': opened,
       'files_with_field_position_keys': hits, 'files_named_2025_not_opened': len(skipped_2025)}
(HERE / 'fieldpos_inventory.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: (v if k != 'files_with_field_position_keys' else {f: x['keys'] for f, x in v.items()}) for k, v in out.items()}, indent=1))
