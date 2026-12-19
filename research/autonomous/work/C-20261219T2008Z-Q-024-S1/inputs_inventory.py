"""C-20261219T2008Z-Q-024-S1: can the workbook preseason-prior formula be re-applied to 2017-2024 with retained inputs?
Inventory only (no outcome computed). Reads: the legacy code bundle's prior.py and priorfit.json sections, the workbook
snapshot's Model Settings text, the acquisition receipt's endpoints, and the foundation recruiting fields; 2025 data is
not loaded. Run from the repository root:
    python3 -I research/autonomous/work/C-20261219T2008Z-Q-024-S1/inputs_inventory.py
"""
import collections, gzip, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
BUNDLE = ROOT / 'research/archive/legacy-spreadsheet/research-code-bundle-2026-10-13.txt'
SNAP = ROOT / 'research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz'
REC = ROOT / 'data/knowledge/acquired/receipt.json'
FOUND = ROOT / 'research/v6/foundation.json.gz'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
txt = BUNDLE.read_text()
files = re.findall(r'=====FILE: (.+?)=====', txt)
fit = json.loads(txt.split('=====FILE: priorfit.json=====')[1].strip().split('=====FILE')[0])
prior_py = txt.split('=====FILE: prior.py=====')[1].split('=====FILE')[0]
S = {s['title']: s['cells'] for s in json.load(gzip.open(SNAP))['sheets']}
ms = {k: v.get('v') for k, v in S['Model Settings'].items() if k in ('A15', 'B13')}
endpoints = sorted(collections.Counter(c['endpoint'] for c in json.load(open(REC))['calls']))
F = json.load(gzip.open(FOUND))['team_seasons']
rec_fields = sorted({k for r in F for k in (r.get('recruiting') or {})})
out = {'note': 'inventory only; no outcome computed; 2025 data not loaded',
       'inputs_sha256': {str(p.relative_to(ROOT)): sha(p) for p in (BUNDLE, SNAP, REC, FOUND)},
       'bundle_files': files,
       'priorfit': fit,
       'prior_py_talent_source': 'talent' in prior_py and "g('talent')" in prior_py,
       'prior_py_returning_source': "g('retPPA')" in prior_py,
       'prior_py_reads_private_roster_pickle': "read_pickle('roster.pkl')" in prior_py,
       'priorfit_fitting_code_in_bundle': any('priorfit' in seg for seg in txt.split('=====FILE: priorfit.json=====')[0:1] if 'json.dump' in seg and 'priorfit' in seg),
       'model_settings_text': ms,
       'acquired_endpoints': endpoints,
       'talent_composite_endpoint_retained': '/teams/talent' in endpoints,
       'foundation_recruiting_fields': rec_fields}
(HERE / 'inputs_inventory.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
