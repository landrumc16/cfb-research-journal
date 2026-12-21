"""Independent review of C-20261220T1609Z-Q-031 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261220T1609Z-Q-031/poll_coverage.py
Coverage only (no result or margin read): labels and team counts of the 2026 weekly AP polls in
research/archive/polls/weekly-polls.json (the 2025 entry is not read), and the weeks present in the workbook
RatingHistory (pre-championship model ratings), to check whether a conference-championship held-out comparison is
possible with retained preserved assessments.
"""
import gzip, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
P = ROOT / 'research/archive/polls/weekly-polls.json'; SNAP = ROOT / 'research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz'
d = json.load(open(P))
ap = d['seasons']['2026']['AP']
S = {s['title']: s['cells'] for s in json.load(gzip.open(SNAP))['sheets']}
weeks = sorted({int(v['v']) for k, v in S['RatingHistory'].items() if re.fullmatch(r'A\d+', k) and int(k[1:]) >= 4 and isinstance(v.get('v'), (int, float))})
out = {'weekly_polls_sha256': hashlib.sha256(open(P, 'rb').read()).hexdigest(), 'policy': d.get('policy'),
       'ap_2026_polls': [{'index': p.get('index'), 'label': p.get('label'), 'teams_ranked': len(p.get('ranks') or {})} for p in ap],
       'workbook_rating_history_weeks': weeks}
(HERE / 'poll_coverage.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
