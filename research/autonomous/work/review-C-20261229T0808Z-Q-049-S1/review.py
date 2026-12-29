"""Independent review of C-20261229T0808Z-Q-049-S1 (desk B, 2026-12-29). Imports the finding's status() and the replay
games()/ridge() (not its output step). Contrary check of evidence_against item 1 (shrinkage): repeat the weeks 1-9 fit
at rating penalty 0.01 and report MAR per season and the mean signed residual of 'eligible' (6+ wins) teams per
season. Regular season; 2025 never loaded. Run from repo root:
python3 -I research/autonomous/work/review-C-20261229T0808Z-Q-049-S1/review.py
"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T0808Z-Q-049-S1/late_departure.py'
code = src.read_text().split('\ndef season(s):')[0]; assert "(HERE / 'late_departure.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge, status, S = g['games'], g['ridge'], g['status'], g['S']
res = {}
for lam in (0.01, 1.0):
    by = {}
    for s in S:
        G = games(s); A = [x for x in G if x['week'] <= 9]; B = [x for x in G if 10 <= x['week'] <= 14]
        r, h = ridge(A, {}, lam); st = status(s); E = []; side = []
        for x in B:
            if x['home'] not in r or x['away'] not in r: continue
            e = x['margin'] - (h * x['hfa'] + r[x['home']] - r[x['away']]); E.append(abs(e))
            if st.get(x['home']) == 'eligible': side.append(e)
            if st.get(x['away']) == 'eligible': side.append(-e)
        by[s] = {'MAR': round(float(np.mean(E)), 3), 'eligible_mean_signed': round(float(np.mean(side)), 3)}
    ref = [by[s]['MAR'] for s in S[:-1]]
    res[str(lam)] = {'by_season': by, 'MAR_2026': by[2026]['MAR'], 'MAR_range_2016_2024': [min(ref), max(ref)],
                     'eligible_negative_seasons_2016_2024': sum(by[s]['eligible_mean_signed'] < 0 for s in S[:-1])}
(HERE / 'review.json').write_text(json.dumps(res, indent=1) + '\n'); print(json.dumps({k: {kk: v[kk] for kk in ('MAR_2026', 'MAR_range_2016_2024', 'eligible_negative_seasons_2016_2024')} | {'eligible_2026': v['by_season'][2026]['eligible_mean_signed']} for k, v in res.items()}, indent=1))
