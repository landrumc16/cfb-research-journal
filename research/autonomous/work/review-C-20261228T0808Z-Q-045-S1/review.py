"""Independent review of C-20261228T0808Z-Q-045-S1 (desk B, 2026-12-28). Imports games() and ridge() from
C-20261223T1608Z-Q-025-S1/replay.py (the finding's source, not its output). Contrary check for estimation noise:
split-half reliability of team ratings (20 random half-splits of each season's games, penalty 0.01, correlation of
the two half ratings, Spearman-Brown to full length), and a noise-corrected strength SD = full rating SD x sqrt(rel).
Also cites the FBS-only margin spread from the desk B review of C-20261228T0008Z-Q-045. Regular season FBS-vs-FBS;
2025 never loaded. Run from repo root: python3 -I research/autonomous/work/review-C-20261228T0808Z-Q-045-S1/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; res = {'by_season': {}}
for s in S:
    G = games(s); full, _ = ridge(G, {}, 0.01); sd = float(np.std(list(full.values()), ddof=1))
    rng = np.random.default_rng(20261228 + s); rs = []
    for _ in range(20):
        idx = rng.permutation(len(G)); a = [G[i] for i in idx[: len(G) // 2]]; b = [G[i] for i in idx[len(G) // 2:]]
        ra, _ = ridge(a, {}, 0.01); rb, _ = ridge(b, {}, 0.01); common = sorted(set(ra) & set(rb))
        rs.append(np.corrcoef([ra[t] for t in common], [rb[t] for t in common])[0, 1])
    rh = float(np.mean(rs)); rel = 2 * rh / (1 + rh)
    res['by_season'][s] = {'rating_sd': round(sd, 3), 'split_half_r': round(rh, 3), 'reliability': round(rel, 3), 'true_sd_est': round(sd * np.sqrt(rel), 3)}
ref = [res['by_season'][s]['true_sd_est'] for s in S[:-1]]
res['true_sd_2026'] = res['by_season'][2026]['true_sd_est']; res['true_sd_range_2016_2024'] = [min(ref), max(ref)]
res['fbs_only_margin_sd_from_review_of_Q045'] = json.load(open(ROOT / 'research/autonomous/work/review-C-20261228T0008Z-Q-045/review.json'))['fbs_only_summary']
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
