"""Independent review check for C-20261225T1220Z-Q-029-S1-S1 (not part of the finding).
Broader file-name search than the finding's (forecast, predict, pregame, backtest): also spread, projection,
probabilit, odds, line, rating-history, snapshot, archive, under data/ and research/ (outside research/autonomous).
For each JSON/JSON.gz hit (2025-named files skipped, nothing opened beyond top-level keys and season fields), report
top-level keys and whether it mentions seasons 2017-2024.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261225T1220Z-Q-029-S1-S1/review_checks.py
"""
import gzip, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
PAT = re.compile(r'forecast|predict|pregame|backtest|spread|projection|probabilit|odds|line|rating.?history|snapshot|archive', re.I)
hits = []
for base in ('data', 'research'):
    for p in sorted((ROOT / base).rglob('*')):
        rel = str(p.relative_to(ROOT))
        if not p.is_file() or rel.startswith('research/autonomous') or '2025' in p.name or not PAT.search(p.name): continue
        info = {'path': rel, 'bytes': p.stat().st_size}
        if p.name.endswith(('.json', '.json.gz')):
            try:
                txt = gzip.open(p, 'rt').read() if p.name.endswith('.gz') else p.read_text()
                info['mentions_2017_2024'] = sorted({y for y in map(str, range(2017, 2025)) if f'"season": {y}' in txt or f'"season":{y}' in txt})
                d = json.loads(txt); info['top_keys'] = sorted(d)[:12] if isinstance(d, dict) else f'list[{len(d)}]'
            except Exception as ex:
                info['error'] = type(ex).__name__
        hits.append(info)
(HERE / 'review_checks.json').write_text(json.dumps(hits, indent=1) + '\n'); print(json.dumps(hits, indent=1)[:6000])
