"""Independent review of C-20261219T0010Z-Q-021 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261219T0010Z-Q-021/robustness.py
(a) P1 using the finding's own rows but restricted to later-season games and to the top decile of pace gap, with CIs;
(b) an alternative pace measure: each team's season-to-date OWN offensive plays per game (finding uses game plays, which
mix in opponents); OLS of game play count on the faster and slower offense's own pace, D = b_S - b_F with CI.
Seasons 2016-2024, 2026; 2025 never loaded; regular season; bootstrap 2,000 game resamples, seed 20261220.
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('p', ROOT / 'research/autonomous/work/C-20261219T0010Z-Q-021/pace_clash.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]
def fit(gs, a='pace_F', b='pace_S'):
    X = np.c_[np.ones(len(gs)), [g[a] for g in gs], [g[b] for g in gs]]; y = np.array([g['plays'] for g in gs], float)
    c = np.linalg.lstsq(X, y, rcond=None)[0]; return c[1], c[2]
def boot(gs, a='pace_F', b='pace_S'):
    rng = np.random.default_rng(20261220); n = len(gs); B = []
    for _ in range(2000):
        s = [gs[i] for i in rng.integers(0, n, n)]; bf, bs = fit(s, a, b); B.append(bs - bf)
    bf, bs = fit(gs, a, b)
    return {'n': n, 'b_fast': round(float(bf), 3), 'b_slow': round(float(bs), 3), 'D': round(float(bs - bf), 3),
            'ci95_D': [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]}
rows = [r for s in SEASONS for r in p.season(s)]
late = [r for r in rows if r['late']]
gap = np.array([r['pace_F'] - r['pace_S'] for r in rows]); top = [r for r, g in zip(rows, gap) if g >= np.percentile(gap, 90)]
# alternative: own offensive plays pace
alt = []
for s in SEASONS:
    rs = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if p.eligible(r)]
    g = defaultdict(dict)
    for r in rs: g[r['game_id']][r['team']] = r
    games = sorted((t[next(iter(t))]['date'], gid, sorted(t.values(), key=lambda r: r['team'])) for gid, t in g.items() if len(t) == 2)
    O, n = defaultdict(float), defaultdict(int); i = 0
    while i < len(games):
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]: j += 1
        for _, gid, (x, y) in games[i:j]:
            if n[x['team']] >= 3 and n[y['team']] >= 3:
                px, py = O[x['team']] / n[x['team']], O[y['team']] / n[y['team']]
                if abs(px - py) >= 0.25:
                    alt.append({'pace_F': max(px, py), 'pace_S': min(px, py), 'plays': x['off']['plays'] + y['off']['plays']})
        for _, gid, (x, y) in games[i:j]:
            for me in (x, y): O[me['team']] += me['off']['plays']; n[me['team']] += 1
        i = j
out = {'note': 'review checks (exploratory; no verdict weight)', 'rows_rebuilt': len(rows),
       'a_later_season_P1': boot(late), 'a_top_decile_gap_P1': boot(top), 'b_own_offense_pace_P1': boot(alt)}
(HERE / 'robustness.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
