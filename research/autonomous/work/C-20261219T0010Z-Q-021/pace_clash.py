"""Q-021: whose pace governs the play count when a fast team meets a slow one, and does the mismatch change scoring
or margin beyond strength? Preregistered in preregistration.md (commit dc41d6d7, pushed before analysis). The total
residual uses the preregistration's stated definition: total - ((F ppg + S papg)/2 + (S ppg + F papg)/2).
Regular season only (R-POST); 2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261219T0010Z-Q-021/pace_clash.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]


def eligible(r):
    o = r.get('off') or {}
    return (r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and (o.get('rush') or 0) + (o.get('db') or 0) >= 30 and o.get('plays'))


def season(s):
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if eligible(r)]
    g = defaultdict(dict)
    for r in rows: g[r['game_id']][r['team']] = r
    games = sorted((t[next(iter(t))]['date'], gid, sorted(t.values(), key=lambda r: r['team'])) for gid, t in g.items() if len(t) == 2)
    P, PF, PA, n = defaultdict(float), defaultdict(float), defaultdict(float), defaultdict(int)
    out, i = [], 0
    while i < len(games):
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]: j += 1
        for date, gid, (x, y) in games[i:j]:
            if n[x['team']] < 3 or n[y['team']] < 3: continue
            px, py = P[x['team']] / n[x['team']], P[y['team']] / n[y['team']]
            if abs(px - py) < 0.5: continue
            F, S = (x, y) if px > py else (y, x); pf_, ps_ = max(px, py), min(px, py)
            f, s_ = F['team'], S['team']
            ppg = lambda t: PF[t] / n[t]; papg = lambda t: PA[t] / n[t]
            out.append({'season': s, 'gid': gid, 'date': date, 'F': f, 'S': s_, 'pace_F': pf_, 'pace_S': ps_,
                        'plays': F['off']['plays'] + S['off']['plays'],
                        'margin_F': F['pf'] - F['pa'], 'total': F['pf'] + F['pa'],
                        'd': ((ppg(f) + papg(s_)) - (ppg(s_) + papg(f))) / 2,
                        'exp_total': (ppg(f) + papg(s_)) / 2 + (ppg(s_) + papg(f)) / 2,
                        'home_F': {'home': 1, 'away': -1}.get(F.get('site'), 0)})
        for date, gid, (x, y) in games[i:j]:
            tot = x['off']['plays'] + y['off']['plays']
            for me in (x, y):
                P[me['team']] += tot; PF[me['team']] += me['pf']; PA[me['team']] += me['pa']; n[me['team']] += 1
        i = j
    gap = np.array([r['pace_F'] - r['pace_S'] for r in out]); cut = np.percentile(gap, 200 / 3)
    med = sorted(r['date'][:10] for r in out)[len(out) // 2]
    for r, gp in zip(out, gap): r['mismatch'] = bool(gp >= cut); r['late'] = r['date'][:10] > med
    return out


def p1(gs):
    X = np.c_[np.ones(len(gs)), [g['pace_F'] for g in gs], [g['pace_S'] for g in gs]]
    b = np.linalg.lstsq(X, np.array([g['plays'] for g in gs], float), rcond=None)[0]
    return b[1], b[2]


def boot(gs, f, seed=20261219):
    rng = np.random.default_rng(seed); n = len(gs); B = [f([gs[i] for i in rng.integers(0, n, n)]) for _ in range(2000)]
    return [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]


def main():
    gs = [g for s in SEASONS for g in season(s)]
    M = np.c_[np.ones(len(gs)), [g['d'] for g in gs], [g['home_F'] for g in gs]]
    b = np.linalg.lstsq(M, np.array([g['margin_F'] for g in gs], float), rcond=None)[0]
    for g, m in zip(gs, M @ b):
        g['r_margin'] = g['margin_F'] - m; g['r_total'] = g['total'] - g['exp_total']
    bF, bS = p1(gs); D = bS - bF; ciD = boot(gs, lambda x: (lambda a: a[1] - a[0])(p1(x)))
    P1 = 'slow governs' if ciD[0] > 0 else 'fast governs' if ciD[1] < 0 else 'shared'
    diff = lambda k: (lambda x: float(np.mean([g[k] for g in x if g['mismatch']]) - np.mean([g[k] for g in x if not g['mismatch']])))
    em, et = diff('r_margin')(gs), diff('r_total')(gs); cm, ct = boot(gs, diff('r_margin')), boot(gs, diff('r_total'))
    eff = (cm[0] > 0 or cm[1] < 0) and abs(em) >= 1.5 or (ct[0] > 0 or ct[1] < 0) and abs(et) >= 3
    none = cm[0] > -1.5 and cm[1] < 1.5 and ct[0] > -3 and ct[1] < 3
    P2 = 'effect' if eff else 'no material effect' if none else 'unclear'
    gov = P1 != 'shared'
    verdict = ('supported' if gov and P2 == 'effect' else 'mixed' if gov != (P2 == 'effect') else
               'contradicted' if P1 == 'shared' and ciD[0] > -0.15 and ciD[1] < 0.15 and P2 == 'no material effect' else 'inconclusive')
    era = {nm: (lambda a: {'b_F': round(float(a[0]), 3), 'b_S': round(float(a[1]), 3)})(p1([g for g in gs if g['season'] in ss]))
           for nm, ss in (('2016-2020', range(2016, 2021)), ('2021-2024+2026', [2021, 2022, 2023, 2024, 2026]))}
    late = [g for g in gs if g['late']]; lF, lS = p1(late)
    doc = {'question': 'Q-021', 'games': len(gs), 'seasons': SEASONS, 'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)', 'pace ties < 0.5 plays'],
           'mean_pace_F': round(float(np.mean([g['pace_F'] for g in gs])), 1), 'mean_pace_S': round(float(np.mean([g['pace_S'] for g in gs])), 1),
           'mean_game_plays': round(float(np.mean([g['plays'] for g in gs])), 1),
           'P1': {'b_F': round(float(bF), 3), 'b_S': round(float(bS), 3), 'D_bS_minus_bF': round(float(D), 3), 'ci95_D': ciD, 'result': P1},
           'margin_model': {'a': round(float(b[0]), 2), 'b_d': round(float(b[1]), 3), 'h': round(float(b[2]), 2)},
           'P2': {'n_mismatch': sum(g['mismatch'] for g in gs), 'margin_resid_diff_F_view': round(em, 2), 'ci95_margin': cm,
                  'total_resid_diff': round(et, 2), 'ci95_total': ct, 'result': P2},
           'descriptive': {'P1_by_era': era, 'P1_later_season': {'n': len(late), 'b_F': round(float(lF), 3), 'b_S': round(float(lS), 3)}},
           'preregistered_verdict': verdict}
    (HERE / 'pace_clash.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
