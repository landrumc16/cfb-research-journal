"""Independent review of C-20261219T0809Z-Q-018-S1 (research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261219T0809Z-Q-018-S1/robustness.py
Uses the finding's own season() rows and its development fit (2016-2021). Checks:
(a) out-of-sample R^2 in later-season validation games only (after each season's median game date: steadier profiles);
(b) an alternative predictor: each team's PREVIOUS full regular season turnover margin per game (giveaway/takeaway
gap), validated on 2022-2024 only (2026 would need 2025, which is never loaded); fitted on 2017-2021.
Bootstrap 2,000 validation-game resamples, seed 20261220.
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('t', ROOT / 'research/autonomous/work/C-20261219T0809Z-Q-018-S1/turnover_predict.py')
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
data = {s: t.season(s) for s in t.SEASONS}
gs = [g for s in t.SEASONS for g in data[s][0]]
dev = [g for g in gs if g['season'] in t.DEV]; val = [g for g in gs if g['season'] in t.VAL]
Xb = lambda G: np.c_[np.ones(len(G)), [g['d'] for g in G], [g['home'] for g in G]]
bb = np.linalg.lstsq(Xb(dev), np.array([g['to_margin'] for g in dev], float), rcond=None)[0]
for G in (dev, val):
    for g, e in zip(G, Xb(G) @ bb): g['r'] = g['to_margin'] - e
def oos(dev_, val_, cols):
    X = lambda G: np.c_[np.ones(len(G)), np.column_stack([[g[c] for g in G] for c in cols])]
    b = np.linalg.lstsq(X(dev_), np.array([g['r'] for g in dev_]), rcond=None)[0]
    y = np.array([g['r'] for g in val_]); p = X(val_) @ b
    r2 = lambda i: 1 - np.sum((y[i] - p[i]) ** 2) / np.sum(y[i] ** 2)
    rng = np.random.default_rng(20261220); n = len(val_); B = [r2(rng.integers(0, n, n)) for _ in range(2000)]
    return {'n_dev': len(dev_), 'n_val': n, 'coef': [round(float(v), 4) for v in b], 'oos_r2': round(float(r2(np.arange(n))), 4),
            'ci95': [round(float(np.percentile(B, q)), 4) for q in (2.5, 97.5)]}
# (a) later-season validation games
dates = {}
for s in t.SEASONS:
    rows = [r for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if t.eligible(r)]
    for r in rows: dates[(s, str(r['game_id']))] = r['date'][:10]
for s in t.VAL:
    ds = sorted(dates[(s, g['gid'])] for g in val if g['season'] == s); med = ds[len(ds) // 2]
    for g in val:
        if g['season'] == s: g['late'] = dates[(s, g['gid'])] > med
late = [g for g in val if g.get('late')]
# (b) previous-season turnover margin per game
prev = {}
for s in [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]:
    tm = defaultdict(lambda: [0.0, 0])
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if not t.eligible(r): continue
        tm[t.nm(r['team'])][0] -= r['off'].get('turnovers') or 0; tm[t.nm(r['team'])][1] += 1
        tm[t.nm(r['opp'])][0] += r['off'].get('turnovers') or 0
    for k, (v, n) in tm.items():
        if n: prev[(s + 1, k)] = v / n
def add_prev(G):
    out = []
    for g in G:
        a, b = prev.get((g['season'], g['h'])), prev.get((g['season'], g['a']))
        if a is not None and b is not None: out.append(dict(g, prev_gap=a - b))
    return out
dev_b = add_prev([g for g in dev if g['season'] >= 2017]); val_b = add_prev([g for g in val if g['season'] in (2022, 2023, 2024)])
out = {'note': 'review checks (exploratory; no verdict weight)',
       'a_later_season_validation': oos(dev, late, ['exp_to', 'havoc_gap']),
       'b_previous_season_turnover_gap': oos(dev_b, val_b, ['prev_gap']),
       'b_combined_with_season_to_date': oos(dev_b, val_b, ['exp_to', 'havoc_gap', 'prev_gap'])}
(HERE / 'robustness.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
