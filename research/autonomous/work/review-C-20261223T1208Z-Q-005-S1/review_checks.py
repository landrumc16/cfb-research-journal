"""Independent review check for C-20261223T1208Z-Q-005-S1 (not part of the finding).
Searches every retained JSON / JSON.gz / CSV file in the checkout and overlay (2025-named files skipped) for
coordinator-like keys or column names, to see whether any coordinator history beyond the 12 staff records exists.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261223T1208Z-Q-005-S1/review_checks.py
"""
import gzip, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
PAT = re.compile(r'coordinator|\boc\b|offensive_?coord|play_?call', re.I)
hits, scanned = {}, 0
for p in sorted(ROOT.rglob('*')):
    if '.git' in p.parts or not p.is_file() or '2025' in p.name or 'autonomous' in p.parts: continue
    if not (p.name.endswith('.json') or p.name.endswith('.json.gz') or p.name.endswith('.csv')): continue
    try:
        txt = (gzip.open(p, 'rt').read() if p.name.endswith('.gz') else p.read_text(errors='ignore'))
    except Exception:
        continue
    scanned += 1
    keys = set(re.findall(r'"([A-Za-z_ ]{2,40})"\s*:', txt)) | (set(txt.splitlines()[0].split(',')) if p.name.endswith('.csv') and txt else set())
    k = sorted(x for x in keys if PAT.search(x))
    if k: hits[str(p.relative_to(ROOT))] = k
out = {'files_scanned': scanned, 'files_with_coordinator_like_keys': hits}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1)[:2500])
