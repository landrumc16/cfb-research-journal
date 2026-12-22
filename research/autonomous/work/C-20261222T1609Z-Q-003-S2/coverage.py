"""Coverage check for C-20261222T1609Z-Q-003-S2: does retained recruiting data separate defensive recruits?
Reads research/v6/foundation.json.gz and research/v6/sources.json only; no web requests; 2025 records counted, not analysed.
Run from the repository root: python3 -I research/autonomous/work/C-20261222T1609Z-Q-003-S2/coverage.py
"""
import gzip, hashlib, json, re
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
fp = ROOT / 'research/v6/foundation.json.gz'; sp = ROOT / 'research/v6/sources.json'
f = json.load(gzip.open(fp)); s = json.loads(sp.read_text())
rec_keys = Counter(); ts_keys = Counter(); n = 0
for t in f['team_seasons']:
    n += 1; ts_keys.update(t.keys()); rec_keys.update((t.get('recruiting') or {}).keys())
pos_pat = re.compile(r'position|defen|\bpos\b|front|secondary|lineman|linebacker', re.I)
src_items = s if isinstance(s, list) else (s.get('sources') if isinstance(s.get('sources'), list) else list(s.get('sources', s).values()))
recruit_src = [x for x in src_items if isinstance(x, dict) and 'recruit' in x.get('id', '')]
local = [str(p.relative_to(ROOT)) for p in ROOT.rglob('*recruits*') if '.git' not in p.parts]
out = {
 'foundation': {'path': str(fp.relative_to(ROOT)), 'sha256': hashlib.sha256(fp.read_bytes()).hexdigest(), 'team_seasons': n,
                'recruiting_fields': sorted(rec_keys), 'team_season_fields': sorted(ts_keys),
                'position_like_fields': sorted(k for k in list(rec_keys) + list(ts_keys) if pos_pat.search(k)),
                'limitations': f.get('limitations')},
 'recruit_sources': {'path': str(sp.relative_to(ROOT)), 'sha256': hashlib.sha256(sp.read_bytes()).hexdigest(),
                     'count': len(recruit_src), 'ids': sorted(x['id'] for x in recruit_src),
                     'hosts': sorted({re.sub(r'^https?://([^/]+)/.*$', r'\1', x.get('url', '')) for x in recruit_src}),
                     'upstream_family': sorted({x.get('upstream_family') for x in recruit_src})},
 'local_player_level_recruit_files': local,
}
(HERE / 'coverage.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
