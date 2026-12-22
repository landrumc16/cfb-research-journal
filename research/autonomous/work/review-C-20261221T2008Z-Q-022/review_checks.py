"""Independent review check for C-20261221T2008Z-Q-022 (not part of the finding).
Loads the finding's qb_early.py source, substitutes returning passingUsage (share of passing plays by returning players,
bounded 0-1, same retained files) for the clipped percentPassingPPA continuity measure, and recomputes T with the same
bootstrap. Nothing else changes. Writes only to this review folder.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261221T2008Z-Q-022/review_checks.py
"""
import json, types
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src_path = ROOT / 'research/autonomous/work/C-20261221T2008Z-Q-022/qb_early.py'
src = src_path.read_text().replace("v.get('percentPassingPPA')", "v.get('passingUsage')")
assert "passingUsage" in src
m = types.ModuleType('m'); m.__file__ = str(src_path); exec(compile(src, str(src_path), 'exec'), m.__dict__)
rows = [x for s in m.SEASONS for x in m.season(s)]
by = defaultdict(list)
for x in rows: by[(x['s'], x['team'])].append(x)
keys = sorted(by); rng = np.random.default_rng(20261221); B = []
for _ in range(2000):
    B.append(m.T([x for i in rng.integers(0, len(keys), len(keys)) for x in by[keys[i]]]))
t = m.T(rows); ci = [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]
out = {'continuity_measure': 'returning passingUsage (0-1)', 'offense_games': len(rows), 'T_dropback_sr': round(float(t), 4), 'ci95': ci,
       'rule_applied': 'supported' if ci[1] < 0 and t <= -0.02 else 'mixed' if ci[1] < 0 else 'contradicted' if ci[0] > -0.02 and ci[1] < 0.02 else 'inconclusive'}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
