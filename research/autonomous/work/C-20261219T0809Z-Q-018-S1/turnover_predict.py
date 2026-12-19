"""C-20261215T2010Z-Q-018-S1: is the turnover-margin surprise predictable pregame from season-to-date turnover and
havoc rates? Preregistered in preregistration.md (commit 8412e59a, pushed before analysis). Regular season only
(R-POST); 2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261219T0809Z-Q-018-S1/turnover_predict.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]
DEV, VAL = [2016, 2017, 2018, 2019, 2020, 2021], [2022, 2023, 2024, 2026]
ALIAS = {'Miami': 'Miami (FL)', 'App State': 'Appalachian State', 'UL Monroe': 'ULM', 'Sam Houston': 'Sam Houston State'}
nm = lambda t: ALIAS.get(t, t)


def eligible(r):
    o = r.get('off') or {}
    return (r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and (o.get('rush') or 0) + (o.get('db') or 0) >= 30 and o.get('plays'))


def season(s):
    """Per game: pregame profiles of both teams (by canonical name) and the outcome, plus an orientation-free store."""
    assert s != 2025
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if eligible(r)]
    g = defaultdict(dict)
    for r in rows: g[r['game_id']][nm(r['team'])] = r
    games = sorted((t[next(iter(t))]['date'], gid, t) for gid, t in g.items() if len(t) == 2)
    A = defaultdict(lambda: defaultdict(float)); n = defaultdict(int); out, pre = [], {}; i = 0
    while i < len(games):
        j = i
        while j < len(games) and games[j][0][:10] == games[i][0][:10]: j += 1
        for date, gid, t in games[i:j]:
            names = list(t)
            if all(n[k] >= 3 for k in names):
                prof = {}
                for k in names:
                    a = A[k]; prof[k] = {'take': a['take'] / n[k], 'give': a['give'] / n[k], 'ppg': a['pf'] / n[k], 'papg': a['pa'] / n[k],
                                         'havoc_raw': a['sk_f'] / a['db_a'] + a['st_f'] / a['ru_a']}
                pre[str(gid)] = prof
                x = sorted(t.values(), key=lambda r: (r.get('site') != 'home', nm(r['team'])))
                h, aw = nm(x[0]['team']), nm(x[1]['team'])
                out.append({'season': s, 'gid': str(gid), 'h': h, 'a': aw, 'home': 1 if x[0].get('site') == 'home' else 0,
                            'to_margin': (t[aw]['off'].get('turnovers') or 0) - (t[h]['off'].get('turnovers') or 0),
                            'margin': t[h]['pf'] - t[h]['pa']})
        for date, gid, t in games[i:j]:
            (k1, r1), (k2, r2) = t.items()
            for (me, r), (op, ro) in (((k1, r1), (k2, r2)), ((k2, r2), (k1, r1))):
                a = A[me]; o, p = r['off'], ro['off']
                a['give'] += o.get('turnovers') or 0; a['take'] += p.get('turnovers') or 0; a['pf'] += r['pf']; a['pa'] += r['pa']
                a['sk_f'] += p.get('sacks') or 0; a['db_a'] += p.get('db') or 0; a['st_f'] += p.get('rush_stuff') or 0; a['ru_a'] += p.get('rush') or 0
                n[me] += 1
        i = j
    hv = [p['havoc_raw'] for prof in pre.values() for p in prof.values()]; mu, sd = np.mean(hv), np.std(hv)
    for prof in pre.values():
        for p in prof.values(): p['havoc_z'] = (p['havoc_raw'] - mu) / sd
    for gme in out:
        H, Aw = pre[gme['gid']][gme['h']], pre[gme['gid']][gme['a']]
        gme['exp_to'] = ((H['take'] + Aw['give']) - (Aw['take'] + H['give'])) / 2
        gme['havoc_gap'] = H['havoc_z'] - Aw['havoc_z']
        gme['d'] = ((H['ppg'] + Aw['papg']) - (Aw['ppg'] + H['papg'])) / 2
    return out, pre


def main():
    data = {s: season(s) for s in SEASONS}
    gs = [g for s in SEASONS for g in data[s][0]]
    dev = [g for g in gs if g['season'] in DEV]; val = [g for g in gs if g['season'] in VAL]
    Xb = lambda G: np.c_[np.ones(len(G)), [g['d'] for g in G], [g['home'] for g in G]]
    bb = np.linalg.lstsq(Xb(dev), np.array([g['to_margin'] for g in dev], float), rcond=None)[0]
    for G in (dev, val):
        for g, e in zip(G, Xb(G) @ bb): g['r'] = g['to_margin'] - e
    Xp = lambda G: np.c_[np.ones(len(G)), [g['exp_to'] for g in G], [g['havoc_gap'] for g in G]]
    bp = np.linalg.lstsq(Xp(dev), np.array([g['r'] for g in dev]), rcond=None)[0]
    yv = np.array([g['r'] for g in val]); pv = Xp(val) @ bp
    r2 = lambda idx: 1 - np.sum((yv[idx] - pv[idx]) ** 2) / np.sum(yv[idx] ** 2)
    rng = np.random.default_rng(20261219); nv = len(val)
    B = [r2(rng.integers(0, nv, nv)) for _ in range(2000)]
    P1 = {'n_dev': len(dev), 'n_val': nv, 'baseline_coef': [round(float(v), 4) for v in bb],
          'coef': dict(zip(['intercept', 'exp_to', 'havoc_gap'], [round(float(v), 4) for v in bp])),
          'oos_r2': round(float(r2(np.arange(nv))), 4), 'ci95': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)],
          'oos_r2_raw_margin_share': round(float(1 - np.sum((np.array([g['to_margin'] for g in val]) - (Xb(val) @ bb + pv)) ** 2) / np.sum((np.array([g['to_margin'] for g in val]) - np.mean([g['to_margin'] for g in val])) ** 2)), 4)}
    # P2: Q-018's 259 games, its standardised turnover surprise
    spec = importlib.util.spec_from_file_location('q18', ROOT / 'research/autonomous/work/C-20261215T2010Z-Q-018/miss_units.py')
    q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
    games, _ = q.load(); X = q.design(games); n = len(games)
    pred = np.array([g['pred'] for g in games]); miss = np.array([g['actual'] for g in games]) - pred
    _, _, _, _, S = q.fit(np.arange(n), X, pred, miss)
    pre26 = data[2026][1]; ex, hg, su = [], [], []
    for i, g in enumerate(games):
        pf = pre26.get(str(g['gid']))
        if not pf or g['home'] not in pf or g['away'] not in pf: continue
        H, Aw = pf[g['home']], pf[g['away']]
        ex.append(((H['take'] + Aw['give']) - (Aw['take'] + H['give'])) / 2); hg.append(H['havoc_z'] - Aw['havoc_z']); su.append(S['to'][i])
    ex, hg, su = map(np.array, (ex, hg, su)); m = len(su)
    def rboot(x):
        R = []
        for _ in range(2000):
            k = rng.integers(0, m, m); R.append(np.corrcoef(x[k], su[k])[0, 1])
        return round(float(np.corrcoef(x, su)[0, 1]), 3), [round(float(np.percentile(R, q_)), 3) for q_ in (2.5, 97.5)]
    r_ex, ci_ex = rboot(ex); r_hg, ci_hg = rboot(hg)
    P2 = {'games_matched': m, 'of': n, 'r_exp_to': r_ex, 'ci95': ci_ex, 'r_havoc_gap_descriptive': r_hg, 'ci95_havoc': ci_hg}
    p1ok = P1['oos_r2'] >= 0.02 and P1['ci95'][0] > 0; p2ok = ci_ex[0] > 0
    verdict = ('supported' if p1ok and p2ok else 'mixed' if p1ok != p2ok else
               'contradicted' if P1['ci95'][1] < 0.01 and ci_ex[0] <= 0 <= ci_ex[1] else 'inconclusive')
    doc = {'question': 'C-20261215T2010Z-Q-018-S1', 'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'],
           'P1_all_games': P1, 'P2_forecast_games': P2, 'preregistered_verdict': verdict}
    (HERE / 'turnover_predict.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
