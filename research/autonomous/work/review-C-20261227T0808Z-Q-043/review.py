"""Independent review of C-20261227T0808Z-Q-043 (desk B, 2026-12-27). Imports games() and ridge() from the finding's
source (C-20261223T1608Z-Q-025-S1/replay.py), not its output. Contrary check: the pooled per-season home edge at
rating penalties 0.01, 1 (the finding's) and 10, and whether 2026 is highest and 2021-2026 monotone at each.
Regular season FBS-vs-FBS; 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261227T0808Z-Q-043/review.py
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261223T1608Z-Q-025-S1/replay.py'
code = src.read_text().split('\npreds, coverage = [], {}')[0]; assert "(HERE / 'replay.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2016, 2025)) + [2026]; G = {s: games(s) for s in S}
res = {}
for lam in (0.01, 1.0, 10.0):
    h = {s: round(float(ridge(G[s], {}, lam)[1]), 2) for s in S}
    seq = [h[s] for s in (2021, 2022, 2023, 2024, 2026)]
    res[str(lam)] = {'by_season': h, '2026_highest': h[2026] == max(h.values()), 'monotone_2021_2026': all(a < b for a, b in zip(seq, seq[1:])),
                     'range_2016_2024': [min(h[s] for s in S[:-1]), max(h[s] for s in S[:-1])]}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps(res, indent=1))
