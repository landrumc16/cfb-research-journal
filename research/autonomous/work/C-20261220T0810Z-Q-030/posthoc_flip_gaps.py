"""Post-hoc (after the preregistered result; no verdict weight). The preregistered band (1.96 SE, about 10.6-18 rating
points) is wide enough that the primary share was close to guaranteed. More informative: (a) how far apart flipped pairs
were, in SE units (median z = |diff| / SE_diff at the earlier week); (b) among all pairs within 1.96 SE at the earlier
week, the share that flipped by the next available week; (c) the same for pairs within 0.5 SE.
Run: python3 -I research/autonomous/work/C-20261220T0810Z-Q-030/posthoc_flip_gaps.py
"""
import importlib.util, json
from itertools import combinations
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / 'rating_movement.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
H = m.history(); d = json.load(open(m.ROOT / 'data/season-2026-report.json'))
s = json.load(open(HERE / 'rating_movement.json'))['residual_sd_points']
played = {}
for g in d['schedule']:
    if not g.get('completed'): continue
    for t in (g['home'], g['away']):
        for w in m.WEEKS:
            if g['week'] <= w: played.setdefault(t, {}).setdefault(w, 0); played[t][w] += 1
se = lambda t, w: s / np.sqrt(played[t][w]) if played.get(t, {}).get(w, 0) >= 3 else None
zf, within_flip, half_flip = [], [], []
for w0, w1 in zip(m.WEEKS, m.WEEKS[1:]):
    T = [t for t in H[w0] if t in H[w1] and se(t, w0)]
    for a, b in combinations(T, 2):
        z = abs(H[w0][a] - H[w0][b]) / np.sqrt(se(a, w0) ** 2 + se(b, w0) ** 2)
        flip = (H[w0][a] - H[w0][b]) * (H[w1][a] - H[w1][b]) < 0
        if flip: zf.append(z)
        if z < 1.96: within_flip.append(flip)
        if z < 0.5: half_flip.append(flip)
out = {'note': 'post-hoc', 'flipped_pairs': len(zf), 'median_z_flipped': round(float(np.median(zf)), 3),
       'p90_z_flipped': round(float(np.percentile(zf, 90)), 3), 'max_z_flipped': round(float(np.max(zf)), 3),
       'pairs_within_1_96_se': len(within_flip), 'share_of_those_that_flipped': round(float(np.mean(within_flip)), 3),
       'pairs_within_0_5_se': len(half_flip), 'share_of_those_that_flipped_0_5': round(float(np.mean(half_flip)), 3)}
(HERE / 'posthoc_flip_gaps.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
