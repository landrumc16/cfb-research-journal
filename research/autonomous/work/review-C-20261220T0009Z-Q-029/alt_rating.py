"""Independent review of C-20261220T0009Z-Q-029 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261220T0009Z-Q-029/alt_rating.py
Uses the finding's own games()/conf_of() and outcome construction, but replaces the reconstructed replay rating with an
independent results-only rating: least squares on actual regular-season FBS-vs-FBS margins of season s (all weeks; margin
capped at 45; home term fitted). Reports (1) per-conference pooled next-season cross-conference residuals with the same
pooled model; (2) the same after adding the team's conference mean rating as a second predictor (does the pattern reflect
regression toward conference means rather than a rating bias?). 2017-2024 outcomes; 2025 never loaded; regular season.
"""
import importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q', ROOT / 'research/autonomous/work/C-20261220T0009Z-Q-029/conference_exposure.py')
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
TG = {s: q.games(s) for s in range(2016, 2025)}
def own_rating(tg):
    use = []
    for g in tg.values():
        if len(g) != 2: continue
        (t1, r1), (t2, r2) = g.items()
        site = {'home': 1, 'away': -1}.get(r1.get('site'), 0)
        use.append((t1, t2, site, max(-45, min(45, r1['pf'] - r1['pa']))))
    teams = sorted({u[0] for u in use} | {u[1] for u in use}); ix = {t: i for i, t in enumerate(teams)}
    X = np.zeros((len(use), len(teams) + 1)); y = np.zeros(len(use))
    for k, (a, b, site, m) in enumerate(use): X[k, ix[a]] = 1; X[k, ix[b]] = -1; X[k, -1] = site; y[k] = m
    sol = np.linalg.lstsq(np.r_[X, np.r_[np.ones(len(teams)), 0][None, :]], np.r_[y, 0], rcond=None)[0]
    return {t: float(sol[ix[t]]) for t in teams}
obs = []
for s, s1 in q.PAIRS:
    R = own_rating(TG[s]); cs, c1 = q.conf_of(TG[s]), q.conf_of(TG[s1])
    cm = defaultdict(list)
    for t, v in R.items(): cm[cs.get(t)].append(v)
    cmean = {c: float(np.mean(v)) for c, v in cm.items()}
    for g in TG[s1].values():
        if len(g) != 2: continue
        (t1, r1), (t2, r2) = g.items()
        if t1 not in R or t2 not in R or cs.get(t1) != c1.get(t1) or cs.get(t2) != c1.get(t2) or cs.get(t1) == cs.get(t2): continue
        for me, op, rm in ((t1, t2, r1), (t2, t1, r2)):
            obs.append({'conf': cs[me], 'd': R[me] - R[op], 'dc': cmean[cs[me]] - cmean[cs[op]],
                        'site': {'home': 1, 'away': -1}.get(rm.get('site'), 0), 'margin': rm['pf'] - rm['pa']})
y = np.array([o['margin'] for o in obs], float)
def per_conf(cols):
    X = np.c_[np.ones(len(obs)), np.column_stack([[o[c] for o in obs] for c in cols])]
    b = np.linalg.lstsq(X, y, rcond=None)[0]; res = y - X @ b
    pc = defaultdict(list)
    for o, r in zip(obs, res):
        if o['conf'] != 'FBS Independents': pc[o['conf']].append(r)
    return {'coef': [round(float(v), 3) for v in b], 'per_conference_mean_residual': {c: round(float(np.mean(v)), 2) for c, v in sorted(pc.items())},
            'sd_of_conference_means': round(float(np.std([np.mean(v) for v in pc.values()])), 2)}
out = {'note': 'review checks (exploratory; no verdict weight); independent results-only rating, all regular-season weeks',
       'team_game_obs': len(obs), 'pooled_model_like_finding': per_conf(['d', 'site']),
       'with_conference_mean_term': per_conf(['d', 'dc', 'site'])}
(HERE / 'alt_rating.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
