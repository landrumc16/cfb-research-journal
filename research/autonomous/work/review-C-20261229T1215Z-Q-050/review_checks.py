"""Independent review check for C-20261229T1215Z-Q-050 (not part of the finding).
Shrinkage sensitivity: weeks 1-7 ridge ratings shrink strong teams toward zero, which by itself makes high-talent
teams beat those ratings later. Rebuild the finding's rows with rating penalties 0.01, 1.0 (finding) and 3.0 and
refit its model; report the talent coefficient for 2026 and pooled 2019-2024 (season fixed effects), with the
finding's team-clustered bootstrap for the pooled coefficient (2,000 reps, its seed).
Run from the repository root: python3 -I research/autonomous/work/review-C-20261229T1215Z-Q-050/review_checks.py
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T1215Z-Q-050/departures.py'
base = src.read_text().split('\nr26 = [x for x in rows')[0]
assert "ridge(A, {}, 1.0)" in base
out = {}
for lam in (0.01, 1.0, 3.0):
    code = base.replace("ridge(A, {}, 1.0)", f"ridge(A, {{}}, {lam})", 1)
    g = {'__file__': str(src), '__name__': 'review'}; exec(compile(code, str(src), 'exec'), g)
    rows, fit, boot = g['rows'], g['fit'], g['boot']
    r26 = [x for x in rows if x['s'] == 2026]; pool = [x for x in rows if x['s'] != 2026]
    out[f'penalty_{lam}'] = {'talent_coef_2026': round(float(fit(r26, False)[0]), 3), 'talent_coef_2019_2024': round(float(fit(pool, True)[0]), 3),
                             'ci95_2019_2024': boot(pool, True)[0], 'n_2026': len(r26), 'n_pool': len(pool)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
