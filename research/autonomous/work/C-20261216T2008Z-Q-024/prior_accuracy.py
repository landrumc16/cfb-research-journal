"""C-20261216T2008Z-Q-024: how closely did the frozen 2026 preseason priors track end-of-regular-season ratings, and
which prior inputs carried the largest errors? Preregistered in preregistration.md (commit 7c25dc64, before analysis).
Reads the public workbook snapshot (Nov 29, 2026) and the production 2026 report from the overlay; no 2025 game data is
loaded (the 2025 end rating is used only as the frozen input field of the 2026 prior). Run from the repository root:
    python3 -I research/autonomous/work/C-20261216T2008Z-Q-024/prior_accuracy.py
"""
import gzip, json, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SNAP = ROOT / 'research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz'
INPUTS = ['last_rating', 'talent_z', 'returning_z', 'new_hc']


def col_rows(cells, cols, first):
    out = {}
    for k, v in cells.items():
        m = re.fullmatch(r'([A-Z]+)(\d+)', k)
        if m and m.group(1) in cols and int(m.group(2)) >= first:
            out.setdefault(int(m.group(2)), {})[m.group(1)] = v.get('v')
    return out


def load():
    S = {s['title']: s['cells'] for s in json.load(gzip.open(SNAP))['sheets']}
    pri = {}
    for r in col_rows(S['PreseasonPrior'], 'ABCDEF', 2).values():
        if isinstance(r.get('A'), str) and all(isinstance(r.get(c), (int, float)) for c in 'CDEF'):
            pri[r['A']] = {'last_rating': r.get('B'), 'talent_z': r['C'], 'returning_z': r['D'], 'new_hc': r['E'], 'prior': r['F']}
    res = {r['A']: r['F'] for r in col_rows(S['Results SOS'], 'ABF', 4).values()
           if isinstance(r.get('A'), str) and isinstance(r.get('F'), (int, float))}
    ada = {r['A']: r['T'] for r in col_rows(S['Teams'], 'AT', 4).values()
           if isinstance(r.get('A'), str) and isinstance(r.get('T'), (int, float))}
    rep = {r['team']: r['rating'] for r in json.load(open(ROOT / 'data/season-2026-report.json'))['rankings']}
    return pri, res, ada, rep


def analyse(pri, tgt, seed=20261216, boot=True):
    teams = sorted(t for t in pri if t in tgt and isinstance(pri[t]['last_rating'], (int, float)))
    p = np.array([pri[t]['prior'] for t in teams]); y = np.array([tgt[t] for t in teams])
    X = {k: np.array([float(pri[t][k]) for t in teams]) for k in INPUTS}
    Z = {k: (X[k] - X[k].mean()) / X[k].std() if k != 'new_hc' else X[k] for k in INPUTS}

    def fit(idx):
        a, b = np.polyfit(p[idx], y[idx], 1)[::-1]
        e = y[idx] - (a + b * p[idx])
        M = np.c_[np.ones(len(idx)), np.column_stack([Z[k][idx] for k in INPUTS])]
        c = np.linalg.lstsq(M, e, rcond=None)[0][1:]
        return a, b, e, dict(zip(INPUTS, c))
    idx = np.arange(len(teams)); a, b, e, c = fit(idx)
    rank = lambda v: v.argsort().argsort()
    out = {'teams': len(teams), 'pearson_r': round(float(np.corrcoef(p, y)[0, 1]), 3),
           'spearman_r': round(float(np.corrcoef(rank(p), rank(y))[0, 1]), 3),
           'calibration': {'a': round(float(a), 2), 'b': round(float(b), 3)},
           'rmse_raw': round(float(np.sqrt(np.mean((y - p) ** 2))), 2), 'rmse_after_calibration': round(float(np.sqrt(np.mean(e ** 2))), 2),
           'sd_target': round(float(y.std()), 2), 'sd_prior': round(float(p.std()), 2),
           'error_coef_points': {k: round(float(v), 2) for k, v in c.items()},
           'input_sd': {k: round(float(X[k].std()), 3) for k in INPUTS}}
    if boot:
        rng = np.random.default_rng(seed); B = {k: [] for k in INPUTS}; first = {k: 0 for k in INPUTS}
        for _ in range(2000):
            bi = rng.integers(0, len(teams), len(teams)); _, _, _, cb = fit(bi)
            for k in INPUTS: B[k].append(cb[k])
            first[max(cb, key=lambda k: abs(cb[k]))] += 1
        out['ci95_error_coef'] = {k: [round(float(np.percentile(B[k], q)), 2) for q in (2.5, 97.5)] for k in INPUTS}
        out['p_largest_abs_coef'] = {k: first[k] / 2000 for k in INPUTS}
        out['largest_errors'] = sorted(({'team': t, 'prior': round(float(p[i]), 1), 'target': round(float(y[i]), 1),
                                         'calibrated_error': round(float(e[i]), 1), **{k: pri[t][k] for k in INPUTS}}
                                        for i, t in enumerate(teams)), key=lambda r: -abs(r['calibrated_error']))[:10]
        out['mean_error_by_new_hc'] = {str(v): round(float(e[X['new_hc'] == v].mean()), 2) for v in (0.0, 1.0)}
        out['n_new_hc'] = int(X['new_hc'].sum())
        out['excluded_no_numeric_last_rating'] = sorted(t for t in pri if t in tgt and not isinstance(pri[t]['last_rating'], (int, float)))
    return out


def main():
    pri, res, ada, rep = load()
    prim = analyse(pri, res)
    ci = prim['ci95_error_coef']; pl = prim['p_largest_abs_coef']
    excl = [k for k in INPUTS if ci[k][0] > 0 or ci[k][1] < 0]; top = max(pl, key=pl.get)
    verdict = ('supported' if excl and pl[top] >= .9 else 'mixed' if excl else
               'contradicted' if all(ci[k][0] > -1.5 and ci[k][1] < 1.5 for k in INPUTS) else 'inconclusive')
    doc = {'question': 'Q-024', 'source': 'workbook-snapshot-2026-11-29 (PreseasonPrior, Results SOS, Teams) and data/season-2026-report.json',
           'reserved': 'no 2025 game data loaded; 2025 end rating used only as the frozen prior input; postseason not used',
           'primary_results_only': prim, 'preregistered_verdict': verdict, 'inputs_ci_excluding_zero': excl,
           'secondary_adaptive_final_nov29': analyse(pri, ada, boot=False),
           'secondary_production_report_dec14': analyse(pri, rep, boot=False),
           'prior_teams': len(pri), 'results_only_teams': len(res)}
    (HERE / 'prior_accuracy.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
