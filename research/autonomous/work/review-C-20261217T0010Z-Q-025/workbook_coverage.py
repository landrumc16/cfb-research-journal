"""Independent review of C-20261217T0010Z-Q-025 (research desk B): coverage of the legacy workbook snapshot's weekly
model series, which the finding did not inventory. Counts rows by week only; reads no score, result, winner, 'Correct'
or probability value (only whether a model-only probability cell is non-empty). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261217T0010Z-Q-025/workbook_coverage.py
"""
import collections, gzip, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SNAP = ROOT / 'research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz'
S = {s['title']: s['cells'] for s in json.load(gzip.open(SNAP))['sheets']}
def rows(cells, cols, first):
    out = collections.defaultdict(dict)
    for k, v in cells.items():
        m = re.fullmatch(r'([A-Z]+)(\d+)', k)
        if m and m.group(1) in cols and int(m.group(2)) >= first:
            out[int(m.group(2))][m.group(1)] = v.get('v')
    return out
hdr = {k: v.get('v') for k, v in S['PredictionHistory'].items() if re.fullmatch(r'[A-Z]+1', k)}
ph = rows(S['PredictionHistory'], {'A', 'P'}, 2)  # A = Week, P = 'Model Win Prob (Home)' (non-empty check only)
ph_weeks = collections.Counter(r['A'] for r in ph.values() if isinstance(r.get('A'), (int, float)))
ph_model = collections.Counter(r['A'] for r in ph.values() if isinstance(r.get('A'), (int, float)) and isinstance(r.get('P'), (int, float)))
rh = rows(S['RatingHistory'], {'A', 'B'}, 4)  # A = Week, B = Team
rh_weeks = collections.Counter(r['A'] for r in rh.values() if isinstance(r.get('A'), (int, float)) and isinstance(r.get('B'), str))
out = {'note': 'coverage only; no outcome or probability values read',
       'snapshot_sha256_prefix': __import__('hashlib').sha256(open(SNAP, 'rb').read()).hexdigest()[:16],
       'prediction_history_headers': {k: hdr[k] for k in sorted(hdr, key=lambda x: (len(x), x))},
       'prediction_history_rows_by_week': {int(k): v for k, v in sorted(ph_weeks.items())},
       'prediction_history_rows_with_model_only_prob_by_week': {int(k): v for k, v in sorted(ph_model.items())},
       'rating_history_teams_by_week': {int(k): v for k, v in sorted(rh_weeks.items())},
       'readme_caveat': 'research/archive/legacy-spreadsheet/README.md: PredictionHistory has no generation timestamps; observational archive records, not certified pregame forecasts; weeks 2-6 carry known contamination after results came in'}
(HERE / 'workbook_coverage.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
