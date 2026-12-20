"""C-20261220T2008Z-Q-011-S1: do unit edges add beyond overall success rate in toss-up games (|d| < 3)?
Preregistered in preregistration.md (commit 59d53d17, before analysis). Uses C-20261215T1613Z-Q-011's unit_edges.py
builder and models; coefficients from all development games (2016-2021). 2025 never loaded; regular season only.
Run from the repository root:
    python3 -I research/autonomous/work/C-20261220T2008Z-Q-011-S1/tossups.py
"""
import importlib.util, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('u', ROOT / 'research/autonomous/work/C-20261215T1613Z-Q-011/unit_edges.py')
u = importlib.util.module_from_spec(spec); spec.loader.exec_module(u)


def main():
    allg = [g for s in u.DEV + u.VAL for g in u.season(s)]
    allg = [g for g in allg if all(np.isfinite(g[k]) for k in ('d', 'rush', 'pass', 'sr'))]
    dev = [g for g in allg if g['season'] in u.DEV]; val = [g for g in allg if g['season'] in u.VAL]
    sub = [g for g in val if abs(g['d']) < 3]; dsub = [g for g in dev if abs(g['d']) < 3]
    y = np.array([g['margin'] for g in sub], float)
    def preds(train):
        yt = np.array([g['margin'] for g in train], float)
        return {m: u.X(sub, c) @ np.linalg.lstsq(u.X(train, c), yt, rcond=None)[0] for m, c in u.MODELS.items()}
    P = preds(dev); Pt = preds(dsub)
    rmse = lambda p, i: float(np.sqrt(np.mean((y[i] - p[i]) ** 2)))
    acc = lambda p, i: float(np.mean(np.sign(p[i]) == np.sign(y[i])))
    n = len(sub); idx = np.arange(n); rng = np.random.default_rng(20261220)
    Bi, Ba, Bt = [], [], []
    for _ in range(2000):
        i = rng.integers(0, n, n)
        Bi.append(rmse(P['M2'], i) - rmse(P['M3'], i)); Ba.append(acc(P['M3'], i) - acc(P['M2'], i)); Bt.append(rmse(Pt['M2'], i) - rmse(Pt['M3'], i))
    ci = lambda B: [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
    imp = rmse(P['M2'], idx) - rmse(P['M3'], idx); c = ci(Bi)
    verdict = ('supported' if c[0] > 0 and imp >= .15 else 'mixed' if c[0] > 0 else 'contradicted' if c[1] < .15 else 'inconclusive')
    doc = {'question': 'C-20261215T1613Z-Q-011-S1', 'n_dev': len(dev), 'n_val': len(val), 'tossup_val_games': n, 'tossup_dev_games': len(dsub),
           'excluded': ['postseason (R-POST)', '2025 entire season (R-2025-W6-14)'],
           'rmse_tossups': {m: round(rmse(P[m], idx), 3) for m in P},
           'improvement_M2_minus_M3': round(imp, 3), 'ci95': c, 'preregistered_verdict': verdict,
           'winner_accuracy': {'M2': round(acc(P['M2'], idx), 3), 'M3': round(acc(P['M3'], idx), 3), 'diff_M3_minus_M2': round(acc(P['M3'], idx) - acc(P['M2'], idx), 3), 'ci95': ci(Ba)},
           'refit_on_dev_tossups': {'improvement': round(rmse(Pt['M2'], idx) - rmse(Pt['M3'], idx), 3), 'ci95': ci(Bt)}}
    (HERE / 'tossups.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
