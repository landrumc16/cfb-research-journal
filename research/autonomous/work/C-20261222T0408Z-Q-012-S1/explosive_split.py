"""C-20261222T0408Z-Q-012-S1: is the explosive edge in underdog explosive-only wins mainly dropback or rushing?
Preregistered in preregistration.md (commit 9915b39c, before analysis). Uses C-20261216T0010Z-Q-012's season() games;
team-game rows supply db_expl / rush_expl. Regular season only (R-POST); 2025 never loaded (R-2025-W6-14).
Run from the repository root:
    python3 -I research/autonomous/work/C-20261222T0408Z-Q-012-S1/explosive_split.py
"""
import gzip, importlib.util, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q', ROOT / 'research/autonomous/work/C-20261216T0010Z-Q-012/sr_vs_ex.py')
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)


def main():
    rows = []
    for s in q.SEASONS:
        games = q.season(s)
        box = {}
        for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
            if r.get('season_type') == 'regular' and r.get('off'):
                box[(r['game_id'], r['team'])] = r['off']
        for g in games:
            if g['exp'] is None or abs(g['exp']) < 0.5: continue
            w, l = (g['a'], g['b']) if g['win'] == 1 else (g['b'], g['a'])
            sgn = 1 if g['win'] == 1 else -1
            w_sr, w_ex = sgn * g['sr'] > 0, sgn * g['ex'] > 0
            ow, ol = box.get((g['gid'], w)), box.get((g['gid'], l))
            if not ow or not ol: continue
            pg = (ow.get('db_expl') or 0) / ow['plays'] - (ol.get('db_expl') or 0) / ol['plays']
            rg = (ow.get('rush_expl') or 0) / ow['plays'] - (ol.get('rush_expl') or 0) / ol['plays']
            fav_is_a = g['exp'] > 0
            rows.append({'ud': (g['win'] == 1) != fav_is_a, 'ex_only': w_ex and not w_sr, 'pg': pg, 'rg': rg})
    share = lambda rs: sum(r['pg'] for r in rs) / sum(r['pg'] + r['rg'] for r in rs)
    U = [r for r in rows if r['ud'] and r['ex_only']]; F = [r for r in rows if not r['ud'] and r['ex_only']]
    rng = np.random.default_rng(20261222); n = len(rows); B = []
    for _ in range(2000):
        b = [rows[i] for i in rng.integers(0, n, n)]
        u = [r for r in b if r['ud'] and r['ex_only']]; f = [r for r in b if not r['ud'] and r['ex_only']]
        B.append((share(u) - share(f), share(u), share(f)))
    B = np.array(B); ci = lambda j: [round(float(np.percentile(B[:, j], p)), 3) for p in (2.5, 97.5)]
    d = share(U) - share(F); c = ci(0)
    verdict = 'supported' if c[0] > 0 else 'contradicted' if c[1] < 0 else 'inconclusive'
    mean = lambda rs, k: round(float(np.mean([r[k] for r in rs])), 4)
    doc = {'question': 'C-20261216T0010Z-Q-012-S1', 'games_with_favorite': n, 'underdog_ex_only_wins': len(U), 'favorite_ex_only_wins': len(F),
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'pass_share_underdog': round(share(U), 3), 'ci_underdog': ci(1), 'pass_share_favorite': round(share(F), 3), 'ci_favorite': ci(2),
           'D': round(d, 3), 'ci95_D': c, 'preregistered_verdict': verdict,
           'mean_gaps': {'underdog_ex_only': {'pass': mean(U, 'pg'), 'rush': mean(U, 'rg')}, 'favorite_ex_only': {'pass': mean(F, 'pg'), 'rush': mean(F, 'rg')}},
           'all_wins_pass_share': {'underdog': round(share([r for r in rows if r['ud']]), 3), 'favorite': round(share([r for r in rows if not r['ud']]), 3)}}
    (HERE / 'explosive_split.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
