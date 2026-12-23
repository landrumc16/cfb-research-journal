"""C-20261223T1208Z-Q-005-S1: feasibility of testing whether sharp tempo swings under a continuing head coach coincide
with a new offensive coordinator, using officially verified coordinator records. Counts only (no association computed):
(1) retained coordinator records (research/v10/identity/staff-and-venue-records.json) by season and role;
(2) the number of continuing-coach team-season transitions with a sharp tempo swing, using Q-005's own builder and
threshold (|change| >= 25 percentile points; 'comparison' group = same coach), and the number of continuing-coach
transitions overall, i.e. how many coordinator facts would need official verification. No tempo-coordinator link is
examined. Regular season 2016-2024 via Q-005's builder; 2025 never loaded. Run from the repository root:
    python3 -I research/autonomous/work/C-20261223T1208Z-Q-005-S1/feasibility.py
"""
import collections, hashlib, importlib.util, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
S = ROOT / 'research/v10/identity/staff-and-venue-records.json'
staff = json.load(open(S))['staff']
spec = importlib.util.spec_from_file_location('tp', ROOT / 'research/autonomous/work/C-20261214T2013Z-Q-005/tempo.py')
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
rows = tp.build()
comp = [r for r in rows if r['group'] == 'comparison']
sharp = [r for r in comp if abs(r['D1']) >= 25]
out = {'note': 'counts only; no tempo-coordinator association examined', 'staff_records_sha256': hashlib.sha256(open(S, 'rb').read()).hexdigest(),
       'retained_coordinator_records': len(staff),
       'records_by_season_role': dict(collections.Counter(f"{r.get('season')} {r.get('role')}" for r in staff)),
       'records_with_V_evidence': sum(1 for r in staff if r.get('evidence') == 'V'),
       'continuing_coach_transitions': len(comp), 'sharp_continuing_transitions_25pt': len(sharp),
       'sharp_by_season': dict(sorted(collections.Counter(r.get('s0', r.get('season')) for r in sharp).items())),
       'coordinator_facts_needed_minimum': 2 * len(sharp),
       'allowance_per_cycle': {'institution_documents': 10, 'web_requests': 25}}
(HERE / 'feasibility.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
