"""C-20261229T0412Z-Q-049: are the no-prior replay's largest misses (top decile of absolute margin error, weeks 5-14)
concentrated in games involving teams new to FBS or their conference (vs two seasons earlier)? Seasons 2018-2024 and
2026. Preregistered in preregistration.md. Imports C-20261228T0412Z-Q-044/predictability.py code up to its season loop
(not its output). 2025 never loaded. Run from repo root: python3 -I research/autonomous/work/C-20261229T0412Z-Q-049/misses.py
"""
import gzip, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261228T0412Z-Q-044/predictability.py'
code = src.read_text().split('\ndef run(s, with_prior):')[0]; assert "(HERE / 'predictability.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
games, ridge = g['games'], g['ridge']
S = list(range(2018, 2025)) + [2026]
def conf(s):
    assert s != 2025
    return {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
def run(s):
    G = games(s); now, before = conf(s), conf(s - 2); new = {t for t in now if before.get(t) != now[t]}; P = []
    for w in sorted({x['week'] for x in G}):
        if not (5 <= w <= 14): continue
        past = [x for x in G if x['week'] < w]; r, h = ridge(past, {}, 3.0, h_fixed=2.5 if not past else None)
        for x in (x for x in G if x['week'] == w):
            if x['margin'] == 0: continue
            m = h * x['hfa'] + r.get(x['home'], 0) - r.get(x['away'], 0)
            P.append({'w': w, 'err': abs(x['margin'] - m), 'new': int(x['home'] in new or x['away'] in new)})
    return P, sorted(new)
def rr(P):
    e = np.array([q['err'] for q in P]); cut = np.quantile(e, 0.9); top = [q for q in P if q['err'] >= cut]
    base = np.mean([q['new'] for q in P]); return (np.mean([q['new'] for q in top]) / base if base else None), top, base
D, NEW = {}, {}
for s in S: D[s], NEW[s] = run(s)
by = {}
for s in S:
    v, top, base = rr(D[s])
    by[s] = {'games': len(D[s]), 'new_teams': len(NEW[s]), 'share_games_with_new_team': round(float(base), 3), 'RR_new_team': round(float(v), 3) if v is not None else None,  # 'is not None' fix after first run (2021 RR 0 was shown as null); reporting only
             'top_decile_share_weeks_5_9': round(float(np.mean([q['w'] <= 9 for q in top])), 3), 'all_share_weeks_5_9': round(float(np.mean([q['w'] <= 9 for q in D[s]])), 3)}
pool = [q for s in S[:-1] for q in D[s]]
# pooled RR uses each season's own top decile
pt = [q for s in S[:-1] for q in rr(D[s])[1]]; pooled = float(np.mean([q['new'] for q in pt]) / np.mean([q['new'] for q in pool]))
rng = np.random.default_rng(20261229); P = D[2026]; B = []
for _ in range(2000):
    v = rr([P[i] for i in rng.integers(0, len(P), len(P))])[0]
    if v is not None: B.append(v)
ci = [round(float(np.percentile(B, 2.5)), 3), round(float(np.percentile(B, 97.5)), 3)]
v26 = by[2026]['RR_new_team']
out = {'by_season': by, 'new_teams_2026_vs_2024': NEW[2026], 'RR_2026': v26, 'ci95_RR_2026': ci, 'RR_pooled_2018_2024': round(pooled, 3),
       'preregistered_verdict': 'supported' if (ci[0] > 1 and ci[0] > pooled) else 'contradicted' if ci[1] <= 1 else 'inconclusive'}
(HERE / 'misses.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'new_teams_2026_vs_2024'}, indent=1)); print(len(NEW[2026]))
