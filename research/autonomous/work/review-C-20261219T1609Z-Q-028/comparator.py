"""Independent review of C-20261219T1609Z-Q-028 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261219T1609Z-Q-028/comparator.py
Checks whether the workbook prior's returning-production input (code bundle prior.py: retPPA; priorfit.json mean 0.418,
SD 0.279 over its 2016-2025 fitting sample) matches the retained percentPPA used by the finding, by comparing
distributions of percentPPA in data/knowledge/acquired/returning-YYYY.json for 2016-2024 (2025 file not opened).
No outcome is read.
"""
import json, re
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
txt = (ROOT / 'research/archive/legacy-spreadsheet/research-code-bundle-2026-10-13.txt').read_text()
fit = json.loads(txt.split('=====FILE: priorfit.json=====')[1].strip())
vals = {}
for s in range(2016, 2025):
    d = json.load(open(ROOT / f'data/knowledge/acquired/returning-{s}.json'))
    rows = d['data'] if isinstance(d, dict) and 'data' in d else d
    it = rows.values() if isinstance(rows, dict) else rows
    v = [r.get('percentPPA') for r in it if isinstance(r, dict) and isinstance(r.get('percentPPA'), (int, float))]
    vals[s] = v
allv = np.array([x for v in vals.values() for x in v])
out = {'workbook_priorfit_ret': {'mean': fit['mean_ret'], 'sd': fit['sd_ret']},
       'retained_percentPPA_2016_2024': {'n': int(len(allv)), 'mean': round(float(allv.mean()), 4), 'sd': round(float(allv.std(ddof=1)), 4)},
       'by_season_mean': {s: round(float(np.mean(v)), 3) for s, v in vals.items()},
       'prior_py_uses': re.findall(r"x\['retPPA'\]=g\('retPPA'\)", txt)[:1]}
(HERE / 'comparator.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
