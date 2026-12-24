"""C-20261224T0008Z-Q-023-S1: does special teams (FG points over expectation, net return-TD points) explain season
margin beyond offensive/defensive success rate and turnover margin? 2026 regular season only (first regular-season-only
special-teams file); 2025 and postseason never used. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261224T0008Z-Q-023-S1/special_teams.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
rows = [r for r in json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows'] if r['season_type'] == 'regular']
st = json.load(open(ROOT / 'data/knowledge/acquired/special_teams_plays-2026.json'))['data']
by_game = defaultdict(dict)
for r in rows: by_game[r['game_id']][r['team']] = r
agg = defaultdict(lambda: defaultdict(float)); missing_opp = 0
for r in rows:
    if not r['team_fbs']: continue
    a = agg[r['team']]; a['g'] += 1; a['margin'] += r['pf'] - r['pa']; a['succ'] += r['off']['succ']; a['plays'] += r['off']['plays']
    o = by_game[r['game_id']].get(r['opp'])
    if o is None: missing_opp += 1; continue
    a['dsucc'] += o['off']['succ']; a['dplays'] += o['off']['plays']; a['to'] += o['off']['turnovers'] - r['off']['turnovers']; a['g_to'] += 1
BINS = ['under_30', '30_39', '40_49', '50_plus']
rate = {b: sum(v[f'fg_made_{b}'] for v in st.values()) / sum(v[f'fg_att_{b}'] for v in st.values()) for b in BINS}
data = []
for t, a in agg.items():
    s = st[t]; g = a['g']
    fg = 3 * sum(s[f'fg_made_{b}'] - s[f'fg_att_{b}'] * rate[b] for b in BINS) / g
    ret = 7 * (s['kickoff_return_td'] + s['punt_return_td'] - s['kickoff_return_td_allowed'] - s['punt_return_td_allowed'] - s['fg_block_td_allowed']) / g
    data.append({'team': t, 'y': a['margin'] / g, 'off_sr': a['succ'] / a['plays'], 'def_sr': a['dsucc'] / a['dplays'],
                 'to': a['to'] / a['g_to'], 'fg_poe': fg, 'ret_td': ret,
                 'punt_avg': s['punt_gross_yards'] / s['punts_with_yards'] if s['punts_with_yards'] else None})
def r2(D, cols):
    X = np.c_[np.ones(len(D)), [[d[c] for c in cols] for d in D]]; y = np.array([d['y'] for d in D])
    b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    return 1 - e @ e / ((y - y.mean()) @ (y - y.mean())), b
M0 = ['off_sr', 'def_sr', 'to']; M1 = M0 + ['fg_poe', 'ret_td']; M2 = M1 + ['punt_avg']
r0, b0 = r2(data, M0); r1, b1 = r2(data, M1)
rng = np.random.default_rng(20261224); B = []; C = []
for _ in range(2000):
    S = [data[i] for i in rng.integers(0, len(data), len(data))]; a0, _ = r2(S, M0); a1, bb = r2(S, M1); B.append(a1 - a0); C.append(bb[-2:])
ci = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
lo, hi = ci(B)
verdict = 'supported' if lo > 0.01 else 'contradicted' if hi < 0.01 else 'inconclusive'
D2 = [d for d in data if d['punt_avg'] is not None]; r2a, _ = r2(D2, M1); r2b, b2 = r2(D2, M2)
sd = {c: float(np.std([d[c] for d in data])) for c in M1}; sdy = float(np.std([d['y'] for d in data]))
out = {'teams': len(data), 'games_missing_opponent_row': missing_opp, 'league_fg_rate_by_bin': {b: round(v, 3) for b, v in rate.items()},
       'sd': {k: round(v, 3) for k, v in sd.items()} | {'y': round(sdy, 2)},
       'R2_M0': round(float(r0), 4), 'R2_M1': round(float(r1), 4), 'dR2': round(float(r1 - r0), 4), 'ci95_dR2': [lo, hi],
       'preregistered_verdict': verdict,
       'M1_coefficients': dict(zip(['intercept'] + M1, [round(float(x), 3) for x in b1])),
       'ci95_fg_poe_coef': ci([c[0] for c in C]), 'ci95_ret_td_coef': ci([c[1] for c in C]),
       'standardized_M1': {c: round(float(b1[i + 1]) * sd[c] / sdy, 3) for i, c in enumerate(M1)},
       'secondary_punting': {'teams': len(D2), 'R2_M1': round(float(r2a), 4), 'R2_M2': round(float(r2b), 4), 'punt_avg_coef': round(float(b2[-1]), 3)}}
(HERE / 'special_teams.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
