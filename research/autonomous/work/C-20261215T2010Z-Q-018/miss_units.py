"""C-20261215T2010Z-Q-018: which observed unit gaps account for the largest 2026 forecast misses?
Preregistered in preregistration.md (commit 5008ca9e, before analysis). Regular season 2026 only; postseason (R-POST)
and 2025 (R-2025-W6-14) never loaded. Forecasts are evaluated, never refitted. Run from the repository root:
    python3 -I research/autonomous/work/C-20261215T2010Z-Q-018/miss_units.py
"""
import gzip, json
from datetime import datetime
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
UNITS = ['rush', 'pass', 'to', 'rz']
# team-game rows use short names; forecasts use catalog names (join fix after run 1 dropped 16 FBS games; disclosed)
ALIAS = {'Miami': 'Miami (FL)', 'App State': 'Appalachian State', 'UL Monroe': 'ULM', 'Sam Houston': 'Sam Houston State'}


def ts(x):
    return datetime.fromisoformat(x.replace('Z', '+00:00'))


def load():
    fc = json.load(open(ROOT / 'data/pregame-2026-history.json'))
    rows = json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows']
    by = {}
    for r in rows:
        by.setdefault(str(r['game_id']), {})[ALIAS.get(r['team'], r['team'])] = r
    games, drop = [], {'not_authentic': 0, 'no_rows': 0, 'ineligible': 0}
    for gid, f in fc.items():
        if f.get('source') != 'generated_before_kickoff' or not f.get('scheduled_kickoff_at') or \
                ts(f['forecast_recorded_at']) >= ts(f['scheduled_kickoff_at']):
            drop['not_authentic'] += 1; continue
        g = by.get(str(gid), {}); h, a = g.get(f['home']), g.get(f['away'])
        if not (h and a):
            drop['no_rows'] += 1; continue
        ok = all(x.get('season_type') == 'regular' and x.get('team_fbs') and x.get('opp_fbs') and x.get('has_plays')
                 and ((x['off'].get('rush') or 0) + (x['off'].get('db') or 0)) >= 30 for x in (h, a))
        if not ok:
            drop['ineligible'] += 1; continue
        games.append({'gid': gid, 'week': f['week'], 'home': f['home'], 'away': f['away'], 'pred': f['home_margin'],
                      'actual': h['pf'] - h['pa'], 'h': h['off'], 'a': a['off'], 'neutral': f.get('neutral_site')})
    return games, drop


def rate(o, n, d):
    return o[n] / o[d] if o.get(d) else None


def design(games):
    rz_all = [rate(g[s], 'rz_td', 'rz_trips') for g in games for s in 'ha']
    rz_mean = float(np.mean([x for x in rz_all if x is not None]))
    X = {u: [] for u in UNITS}
    for g in games:
        h, a = g['h'], g['a']
        X['rush'].append(rate(h, 'rush_succ', 'rush') - rate(a, 'rush_succ', 'rush'))
        X['pass'].append(rate(h, 'db_succ', 'db') - rate(a, 'db_succ', 'db'))
        X['to'].append((a.get('turnovers') or 0) - (h.get('turnovers') or 0))
        rh, ra = rate(h, 'rz_td', 'rz_trips'), rate(a, 'rz_td', 'rz_trips')
        X['rz'].append((rz_mean if rh is None else rh) - (rz_mean if ra is None else ra))
    return {u: np.array(v, float) for u, v in X.items()}


def fit(idx, X, pred, miss):
    p = pred[idx]; A = np.c_[np.ones(len(idx)), p]
    S = {}
    for u in UNITS:
        x = X[u][idx]; b = np.linalg.lstsq(A, x, rcond=None)[0]; e = x - A @ b
        S[u] = e / e.std(ddof=1)
    y = miss[idx]

    def r2(us):
        M = np.c_[np.ones(len(idx))] if not us else np.c_[np.ones(len(idx)), np.column_stack([S[u] for u in us])]
        b = np.linalg.lstsq(M, y, rcond=None)[0]; res = y - M @ b
        return 1 - res.var() / y.var(), b
    full, b = r2(UNITS)
    uniq = {u: full - r2([v for v in UNITS if v != u])[0] for u in UNITS}
    alone = {u: r2([u])[0] for u in UNITS}
    return full, uniq, alone, dict(zip(UNITS, b[1:])), S


def main():
    games, drop = load()
    n = len(games); X = design(games)
    pred = np.array([g['pred'] for g in games]); act = np.array([g['actual'] for g in games]); miss = act - pred
    idx = np.arange(n)
    full, uniq, alone, coef, S = fit(idx, X, pred, miss)
    rng = np.random.default_rng(20261215); first = {u: 0 for u in UNITS}; U = {u: [] for u in UNITS}; F = []
    for _ in range(2000):
        bi = rng.choice(n, n); f, uq, _, _, _ = fit(bi, X, pred, miss)
        F.append(f); first[max(uq, key=uq.get)] += 1
        for u in UNITS: U[u].append(uq[u])
    pf = {u: first[u] / 2000 for u in UNITS}
    top = sorted(pf, key=pf.get, reverse=True)
    verdict = 'supported' if pf[top[0]] >= .9 else 'mixed' if pf[top[0]] + pf[top[1]] >= .9 else 'inconclusive'
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]

    def top_unit(i):
        contrib = {u: coef[u] * S[u][i] for u in UNITS}
        same = {u: c for u, c in contrib.items() if np.sign(c) == np.sign(miss[i])}
        return max(same, key=lambda u: abs(same[u])) if same else 'none'
    cut = np.percentile(np.abs(miss), 90); big = [i for i in range(n) if abs(miss[i]) >= cut]
    cnt = lambda ids: {u: sum(top_unit(i) == u for i in ids) for u in UNITS + ['none']}
    big_rows = sorted(({'game_id': games[i]['gid'], 'week': games[i]['week'], 'home': games[i]['home'], 'away': games[i]['away'],
                        'forecast_home_margin': round(pred[i], 1), 'actual_home_margin': int(act[i]), 'miss': round(miss[i], 1),
                        'top_unit': top_unit(i),
                        'gaps': {u: round(float(X[u][i]), 3) for u in UNITS},
                        'surprise_z': {u: round(float(S[u][i]), 2) for u in UNITS}} for i in big), key=lambda r: -abs(r['miss']))
    wrong = float(np.mean(np.sign(pred) != np.sign(act)))
    doc = {'question': 'Q-018', 'games': n, 'dropped': drop, 'weeks': [min(g['week'] for g in games), max(g['week'] for g in games)],
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)'], 'field_position': 'not in retained team-game rows [U]',
           'mean_abs_miss': round(float(np.mean(np.abs(miss))), 2), 'mean_miss': round(float(miss.mean()), 2),
           'wrong_winner_share': round(wrong, 3),
           'r2_full': round(full, 3), 'ci95_r2_full': ci(F),
           'unique_r2': {u: round(uniq[u], 3) for u in UNITS}, 'ci95_unique_r2': {u: ci(U[u]) for u in UNITS},
           'r2_alone': {u: round(alone[u], 3) for u in UNITS},
           'coef_points_per_sd_surprise': {u: round(float(coef[u]), 2) for u in UNITS},
           'raw_gap_sd': {u: round(float(X[u].std(ddof=1)), 3) for u in UNITS},
           'p_ranks_first': pf, 'preregistered_verdict': verdict,
           'largest_misses_cut_abs_miss': round(float(cut), 1), 'largest_misses_n': len(big),
           'top_unit_counts_largest': cnt(big), 'top_unit_counts_all': cnt(range(n)),
           'largest_misses': big_rows}
    (HERE / 'miss_units.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    d = main(); print(json.dumps({k: v for k, v in d.items() if k != 'largest_misses'}, indent=1))
    for r in d['largest_misses'][:12]: print(r['week'], r['home'], r['away'], r['forecast_home_margin'], r['actual_home_margin'], r['miss'], r['top_unit'], r['surprise_z'])
