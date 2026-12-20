"""Independent review of C-20261220T0810Z-Q-030 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261220T0810Z-Q-030/intervals.py
Per consecutive available week pair in the workbook RatingHistory (2026), with the seven older spellings mapped to the
later names: teams compared, Spearman rank correlation, median and 90th percentile absolute rating change, and the
change in the cross-team rating SD (a scale change would signal a model or input change rather than game results).
Also counts how many teams' week-w ratings change between weeks when they did not play (bye), if any, using the 2026
report schedule. No 2025 data; postseason not used.
"""
import gzip, json, re
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
ALIAS = {'Connecticut': 'UConn', 'FAU': 'Florida Atlantic', 'FIU': 'Florida International', 'Hawaii': "Hawai'i",
         'North Carolina State': 'NC State', 'San Jose State': 'San José State', 'UMass': 'Massachusetts'}
S = {s['title']: s['cells'] for s in json.load(gzip.open(ROOT / 'research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz'))['sheets']}
rows = defaultdict(dict)
for k, v in S['RatingHistory'].items():
    m = re.fullmatch(r'([A-C])(\d+)', k)
    if m and int(m.group(2)) >= 4: rows[int(m.group(2))][m.group(1)] = v.get('v')
H = defaultdict(dict)
for r in rows.values():
    if isinstance(r.get('A'), (int, float)) and isinstance(r.get('B'), str) and isinstance(r.get('C'), (int, float)):
        H[int(r['A'])][ALIAS.get(r['B'], r['B'])] = float(r['C'])
rep = json.load(open(ROOT / 'data/season-2026-report.json'))
played = defaultdict(set)
for g in rep['schedule']:
    if g.get('completed') and g.get('week') is not None:
        for t in (g.get('home') or g.get('home_team'), g.get('away') or g.get('away_team')):
            if t: played[int(g['week'])].add(t)
weeks = sorted(H)
rank = lambda a: np.argsort(np.argsort(a))
out = {'weeks_present': weeks, 'intervals': {}}
for w0, w1 in zip(weeks, weeks[1:]):
    ts = sorted(set(H[w0]) & set(H[w1])); a = np.array([H[w0][t] for t in ts]); b = np.array([H[w1][t] for t in ts]); d = np.abs(b - a)
    byes = [t for t in ts if all(t not in played[w] for w in range(w0 + 1, w1 + 1))]
    out['intervals'][f'{w0}-{w1}'] = {'teams': len(ts), 'spearman': round(float(np.corrcoef(rank(a), rank(b))[0, 1]), 4),
        'median_abs_change': round(float(np.median(d)), 2), 'p90_abs_change': round(float(np.percentile(d, 90)), 2),
        'sd_week0': round(float(a.std()), 2), 'sd_week1': round(float(b.std()), 2),
        'bye_teams': len(byes), 'bye_median_abs_change': round(float(np.median([abs(H[w1][t] - H[w0][t]) for t in byes])), 2) if byes else None}
(HERE / 'intervals.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
