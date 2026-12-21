"""C-20261214T0815Z-Q-004-S1: does adding defensive ppd allowed to the survival model reduce the lasting-cohort year-4
offensive gain? Preregistered in preregistration.md (commit c6c59b23, pushed before analysis). Reuses
C-20261214T0815Z-Q-004's survivorship.py (build, logit, null windows, bootstrap design). Regular season only (R-POST);
2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261221T0810Z-Q-004-S1/defense_selection.py
"""
import importlib.util, json, statistics as st
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q4', ROOT / 'research/autonomous/work/C-20261214T0815Z-Q-004/survivorship.py')
q4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(q4)
ps = q4.ps


def def_table(season):
    by_game = defaultdict(list)
    for r in ps.load(season):
        if r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays') and r.get('off'):
            by_game[r['game_id']].append(r)
    tg = []
    for pair in by_game.values():
        if len(pair) == 2:
            a, b = pair
            for me, them in ((a, b), (b, a)):
                o = me['off']
                if o['rush'] + o['db'] == 0 or not o.get('drives'): continue
                tg.append({'team': me['team'], 'opp': them['team'], 'o': o, 'd': them['off']})
    teams = defaultdict(list)
    for g in tg: teams[g['team']].append(g)
    teams = {t: gs for t, gs in teams.items() if len(gs) >= 6}
    rate = lambda gs, side: (sum(g[side]['drive_pts'] for g in gs) / sum(g[side]['drives'] for g in gs)) if sum(g[side].get('drives') or 0 for g in gs) else None
    raw_off = {t: rate(gs, 'o') for t, gs in teams.items()}; raw_def = {t: rate(gs, 'd') for t, gs in teams.items()}
    league = st.mean(v for v in raw_off.values() if v is not None)
    adj = {}
    for t, gs in teams.items():
        opp = [raw_off[g['opp']] for g in gs if raw_off.get(g['opp']) is not None]
        if raw_def[t] is not None and opp: adj[t] = raw_def[t] - st.mean(opp) + league
    vals = list(adj.values())
    return {q4.canon(t): 100 - round(100 * sum(v < x for v in vals) / (len(vals) - 1)) for t, x in adj.items()}


def main():
    starts, windows, rho = q4.build()
    D = {s: def_table(s) for s in q4.SEASONS}
    rd = {}
    for k in (1, 2, 3):
        xs = [(D[s][t], D[s + k][t]) for s in q4.SEASONS if s + k in D for t in D[s] if t in D[s + k]]
        a, b = np.array(xs, float).T; rd[k] = float(np.corrcoef(a, b)[0, 1])
    def dex(w):
        t, s0 = w['team'], w['s0']
        if any(t not in D.get(s, {}) for s in range(s0 - 1, s0 + 3)): return None
        return [D[s0 + k - 1][t] - (50 + rd[k] * (D[s0 - 1][t] - 50)) for k in (1, 2, 3)]
    for w in starts + windows: w['dex'] = dex(w)
    starts = [w for w in starts if w['dex'] is not None]; windows = [w for w in windows if w['dex'] is not None]
    Xo = lambda ws: np.array([w['ex']['ppd_adj'][:3] + w['wp'] for w in ws], float)
    Xd = lambda ws: np.array([w['ex']['ppd_adj'][:3] + w['wp'] + w['dex'] for w in ws], float)
    def gains(st_, wi):
        y = np.array([w['lasted'] for w in st_], float); null = [w for w in wi if not w['is_start']]
        out = {}
        for name, Xf in (('off', Xo), ('def', Xd)):
            pred, b = q4.logit(Xf(st_), y); p = pred(Xf(null))
            out[name] = {}
            for m in q4.MEAS:
                for k in (1, 2, 3, 4):
                    o = np.mean([w['ex'][m][k - 1] for w in st_ if w['lasted']])
                    nn = float(np.sum(p * np.array([w['ex'][m][k - 1] for w in null])) / p.sum())
                    out[name][(m, k)] = (o, nn, o - nn)
            out[name + '_coef'] = b
        return out
    pt = gains(starts, windows)
    teams = sorted({w['team'] for w in windows}); st_by = defaultdict(list); wi_by = defaultdict(list)
    for w in starts: st_by[w['team']].append(w)
    for w in windows: wi_by[w['team']].append(w)
    rng = np.random.default_rng(20261214); B = defaultdict(list)
    for _ in range(q4.REPS):
        pick = rng.choice(len(teams), len(teams))
        s = [w for i in pick for w in st_by[teams[i]]]; wv = [w for i in pick for w in wi_by[teams[i]]]
        if sum(w['lasted'] for w in s) < 5: continue
        g = gains(s, wv)
        for key in g['off']:
            B[('off',) + key].append(g['off'][key][2]); B[('def',) + key].append(g['def'][key][2])
            B[('delta',) + key].append(g['def'][key][2] - g['off'][key][2])
    ci = lambda key: [round(float(np.percentile(B[key], q)), 1) for q in (2.5, 97.5)]
    tab = {m: {f'year{k}': {'O': round(pt['off'][(m, k)][0], 1), 'N_off': round(pt['off'][(m, k)][1], 1), 'G_off': round(pt['off'][(m, k)][2], 1),
                             'ci_G_off': ci(('off', m, k)), 'N_def': round(pt['def'][(m, k)][1], 1), 'G_def': round(pt['def'][(m, k)][2], 1),
                             'ci_G_def': ci(('def', m, k)), 'delta': round(pt['def'][(m, k)][2] - pt['off'][(m, k)][2], 1), 'ci_delta': ci(('delta', m, k))}
                for k in (1, 2, 3, 4)} for m in q4.MEAS}
    p4 = tab['ppd_adj']['year4']; lo, hi = p4['ci_delta']
    verdict = 'supported' if hi < 0 else 'contradicted' if lo > -2 and hi < 2 else 'inconclusive'
    doc = {'question': 'C-20261214T0815Z-Q-004-S1', 'n_starts': len(starts), 'n_lasted': sum(w['lasted'] for w in starts),
           'n_null_windows': sum(not w['is_start'] for w in windows), 'rho_def': {k: round(v, 3) for k, v in rd.items()},
           'selection_coefs_standardized': {'off_model': [round(float(x), 3) for x in pt['off_coef']], 'def_model': [round(float(x), 3) for x in pt['def_coef']]},
           'table': tab, 'preregistered_verdict': verdict, 'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)']}
    (HERE / 'defense_selection.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    d = main(); print(json.dumps({k: v for k, v in d.items() if k != 'table'}, indent=1))
    for m, t in d['table'].items():
        for y, v in t.items(): print(m, y, v)
