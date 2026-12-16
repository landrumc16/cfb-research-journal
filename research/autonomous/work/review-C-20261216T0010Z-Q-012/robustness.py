"""Independent review of C-20261216T0010Z-Q-012 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261216T0010Z-Q-012/robustness.py
The finding's favorite is set by season-to-date points plus a fixed 2.5-point home term. Checks whether the underdog
explosive-only excess (P2) survives other favorite definitions: (a) only games with a clear favorite (|expected| >= 7);
(b) favorite by season-to-date success-rate differential (offense SR + opponent SR allowed, both sides, plus a home
term of 0.01), a different strength measure; (c) the explosive-only excess restricted to one-score games (margin <= 8).
Rows rebuilt with the finding's own season() builder (2025 never loaded; regular season). Bootstrap 2000, seed 20261217.
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q', ROOT / 'research/autonomous/work/C-20261216T0010Z-Q-012/sr_vs_ex.py')
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)

def sr_expect(s):
    """season-to-date SR-based expectation per game id (home/alphabetical perspective as in the finding)."""
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']
            if r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays') and r.get('off')]
    g = defaultdict(dict)
    for r in rows: g[r['game_id']][r['team']] = r
    games = sorted(((a['date'], gid, a, b) for gid, t in g.items() if len(t) == 2
                    for a, b in [sorted(t.values(), key=lambda r: (r.get('site') != 'home', r['team']))]), key=lambda x: (x[0], x[1]))
    A = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0]); out = {}; i = 0
    while i < len(games):
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]: j += 1
        for _, gid, a, b in games[i:j]:
            x, y = A[a['team']], A[b['team']]
            if x[4] >= 3 and y[4] >= 3 and x[1] and y[1] and x[3] and y[3]:
                out[gid] = ((x[0] / x[1] + y[2] / y[3]) - (y[0] / y[1] + x[2] / x[3])) / 2 + (0.01 if a.get('site') == 'home' else 0)
        for _, gid, a, b in games[i:j]:
            for me, op in ((a, b), (b, a)):
                c = A[me['team']]; c[0] += me['off'].get('succ') or 0; c[1] += me['off'].get('plays') or 0
                c[2] += op['off'].get('succ') or 0; c[3] += op['off'].get('plays') or 0; c[4] += 1
        i = j
    return out

games = []; srx = {}
for s in q.SEASONS:
    games += q.season(s); srx.update({(s, k): v for k, v in sr_expect(s).items()})
margin = {}
for s in q.SEASONS:
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        margin[(s, r['game_id'])] = abs(r['pf'] - r['pa'])

def classify(g, fav_is_a):
    sgn = 1 if g['win'] == 1 else -1; w_sr, w_ex = sgn * g['sr'] > 0, sgn * g['ex'] > 0
    return {'ud': (g['win'] == 1) != fav_is_a, 'ex_only': w_ex and not w_sr}

def test(rows, seed=20261217):
    rng = np.random.default_rng(seed); m = len(rows)
    def d(ids):
        u = [rows[i]['ex_only'] for i in ids if rows[i]['ud']]; f = [rows[i]['ex_only'] for i in ids if not rows[i]['ud']]
        return np.mean(u) - np.mean(f), len(u), len(f), np.mean(u), np.mean(f)
    pt, nu, nf, su, sf = d(range(m)); bs = [d(rng.integers(0, m, m))[0] for _ in range(2000)]
    return {'games': m, 'underdog_wins': nu, 'favorite_wins': nf, 'ex_only_underdog': round(float(su), 4), 'ex_only_favorite': round(float(sf), 4),
            'delta_ex_only': round(float(pt), 4), 'ci95': [round(float(np.percentile(bs, p)), 4) for p in (2.5, 97.5)]}

clear = [classify(g, g['exp'] > 0) for g in games if g['exp'] is not None and abs(g['exp']) >= 7]
srfav = [classify(g, srx[(g['season'], g['gid'])] > 0) for g in games if (g['season'], g['gid']) in srx and abs(srx[(g['season'], g['gid'])]) >= 0.005]
onescore = [classify(g, g['exp'] > 0) for g in games if g['exp'] is not None and abs(g['exp']) >= 0.5 and margin[(g['season'], g['gid'])] <= 8]
agree = sum(1 for g in games if g['exp'] is not None and abs(g['exp']) >= 0.5 and (g['season'], g['gid']) in srx and abs(srx[(g['season'], g['gid'])]) >= 0.005
            and (g['exp'] > 0) == (srx[(g['season'], g['gid'])] > 0))
both = sum(1 for g in games if g['exp'] is not None and abs(g['exp']) >= 0.5 and (g['season'], g['gid']) in srx and abs(srx[(g['season'], g['gid'])]) >= 0.005)
out = {'note': 'review checks (exploratory; no verdict weight)', 'games_rebuilt': len(games),
       'a_clear_favorite_abs_exp_ge_7': test(clear), 'b_sr_based_favorite': test(srfav),
       'b_favorite_agreement_points_vs_sr': round(agree / both, 3), 'c_one_score_games': test(onescore)}
(HERE / 'robustness.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
