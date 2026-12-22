"""Independent review check for C-20261222T0408Z-Q-012-S1 (not part of the finding).
Explosive runs (10+ yards) are defined more loosely than explosive passes (20+ yards; production v8_sources.py line 37),
so raw gaps favour runs. Here each gap is scaled by its type's league mean rate per play (all eligible team-game rows
of the same seasons), and the dropback share of the scaled edge is recomputed per group, same games, same bootstrap.
Run from the repository root: python3 -I research/autonomous/work/review-C-20261222T0408Z-Q-012-S1/review_checks.py
"""
import gzip, importlib.util, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('e', ROOT / 'research/autonomous/work/C-20261222T0408Z-Q-012-S1/explosive_split.py')
e = importlib.util.module_from_spec(spec); spec.loader.exec_module(e); q = e.q
rows, dbr, rur = [], [], []
for s in q.SEASONS:
    games = q.season(s); box = {}
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if r.get('season_type') == 'regular' and r.get('off'): box[(r['game_id'], r['team'])] = r['off']
    for g in games:
        for t in (g['a'], g['b']):
            o = box.get((g['gid'], t))
            if o: dbr.append((o.get('db_expl') or 0) / o['plays']); rur.append((o.get('rush_expl') or 0) / o['plays'])
        if g['exp'] is None or abs(g['exp']) < 0.5: continue
        w, l = (g['a'], g['b']) if g['win'] == 1 else (g['b'], g['a'])
        sgn = 1 if g['win'] == 1 else -1
        ow, ol = box.get((g['gid'], w)), box.get((g['gid'], l))
        if not ow or not ol: continue
        rows.append({'ud': (g['win'] == 1) != (g['exp'] > 0), 'ex_only': sgn * g['ex'] > 0 and not sgn * g['sr'] > 0,
                     'pg': (ow.get('db_expl') or 0) / ow['plays'] - (ol.get('db_expl') or 0) / ol['plays'],
                     'rg': (ow.get('rush_expl') or 0) / ow['plays'] - (ol.get('rush_expl') or 0) / ol['plays']})
mdb, mru = float(np.mean(dbr)), float(np.mean(rur))
for r in rows: r['pn'] = r['pg'] / mdb; r['rn'] = r['rg'] / mru
share = lambda rs: sum(r['pn'] for r in rs) / sum(r['pn'] + r['rn'] for r in rs)
U = [r for r in rows if r['ud'] and r['ex_only']]; F = [r for r in rows if not r['ud'] and r['ex_only']]
rng = np.random.default_rng(20261222); n = len(rows); B = []
for _ in range(2000):
    b = [rows[i] for i in rng.integers(0, n, n)]
    B.append((share([r for r in b if r['ud'] and r['ex_only']]) - share([r for r in b if not r['ud'] and r['ex_only']]),
              share([r for r in b if r['ud'] and r['ex_only']]), share([r for r in b if not r['ud'] and r['ex_only']])))
B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], p)), 3) for p in (2.5, 97.5)]
out = {'league_mean_rate_per_play': {'dropback_explosive': round(mdb, 4), 'rush_explosive': round(mru, 4)},
       'underdog_ex_only': len(U), 'favorite_ex_only': len(F),
       'scaled_pass_share_underdog': round(share(U), 3), 'ci_underdog': ci(1), 'scaled_pass_share_favorite': round(share(F), 3), 'ci_favorite': ci(2),
       'D_scaled': round(share(U) - share(F), 3), 'ci_D': ci(0)}
(HERE / 'review_checks.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
