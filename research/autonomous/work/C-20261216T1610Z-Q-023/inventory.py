"""C-20261216T1610Z-Q-023: inventory of special-teams and field-position measures in retained repository data.
Inventory only: reads file structure, season coverage and provenance receipts; computes no association with margin.
2025 files are listed by name from receipts but their contents are never opened (R-2025-W6-14).
Run from the repository root: python3 -I research/autonomous/work/C-20261216T1610Z-Q-023/inventory.py
"""
import gzip, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
ACQ = ROOT / 'data/knowledge/acquired'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
out = {'inventory_only': True, 'files': {}}
# 1 team-game rows (game level): which drive / special-teams fields exist
tg = json.load(gzip.open(ROOT / 'research/v8/team-games/2024.json.gz'))['rows']
offk = sorted({k for r in tg if r.get('off') for k in r['off']})
out['team_games_off_fields'] = offk
out['team_games_special_or_field_position_fields'] = [k for k in offk if re.search(r'punt|kick|fg|field|start|return|special', k)]
# 2 season-level files (2025 never opened)
for kind in ('special_teams', 'special_teams_plays'):
    seasons = sorted(int(m.group(1)) for p in ACQ.glob(f'{kind}-*.json') if (m := re.fullmatch(rf'{kind}-(\d{{4}})\.json', p.name)))
    opened = [s for s in seasons if s != 2025]
    d = json.load(open(ACQ / f'{kind}-2024.json'))
    fields = sorted({k for v in d['data'].values() for k in v})
    out['files'][kind] = {'seasons_present': seasons, 'seasons_opened': opened, 'season_2026_present': 2026 in seasons,
                          'level': d.get('scope'), 'fields': fields,
                          'teams_per_season': {s: len(json.load(open(ACQ / f'{kind}-{s}.json'))['data']) for s in opened},
                          'sha256': {s: sha(ACQ / f'{kind}-{s}.json') for s in opened}}
# 3 provenance
pr = json.load(open(ACQ / 'special_teams_plays-receipt.json'))
ins = list(pr['inputs_sha256'])
out['special_teams_plays_inputs'] = {'n_input_files': len(ins),
                                     'postseason_input_files': sum('seasonTypepostseason' in i for i in ins),
                                     'regular_input_files': sum('seasonTyperegular' in i for i in ins),
                                     'source': pr['source'], 'snapshot_commit': pr['snapshot_commit'], 'receipt_sha256': sha(ACQ / 'special_teams_plays-receipt.json')}
rc = json.load(open(ACQ / 'receipt.json'))
calls = [c for c in rc['calls'] if c.get('kind') in ('season_stats', 'advanced_stats') and c.get('season') == 2024]
out['special_teams_season_file_source_calls_2024'] = [{'endpoint': c['endpoint'], 'query': c['query']} for c in calls]
out['special_teams_season_file_season_type_parameter'] = any('seasonType' in c['query'] for c in calls)
out['receipt_sha256'] = sha(ACQ / 'receipt.json')
(HERE / 'inventory.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'files'}, indent=1))
for k, v in out['files'].items(): print(k, v['seasons_present'], v['level'], v['fields'])
