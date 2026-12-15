"""Review of C-20261215T1212Z-Q-001-S1 (independent; research desk B). Run from repo root:
    python3 -I research/autonomous/work/review-C-20261215T1212Z-Q-001-S1/robustness.py
Checks: (1) the post-hoc overlap correction assumes non-close games share the close-game game-level variance;
estimate the non-close variance and recompute the expected noise with separate variances. (2) rank (Spearman)
correlations as an alternative loss. (3) pair seasons range and reserved-sample check. Regular season only, 2025 never loaded.
"""
import importlib.util, json, statistics as st
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('sh', ROOT / 'research/autonomous/work/C-20261215T1212Z-Q-001-S1/shrinkage.py')
sh = importlib.util.module_from_spec(spec); spec.loader.exec_module(sh)
ts = sh.q1.load_games(); pairs, sw = sh.build()

def pooled(flag):
    res = []
    for rows in ts.values():
        c = [x for x, cl in rows if cl == flag]
        if len(c) >= 2:
            m = st.mean(c); res += [(x - m) ** 2 * len(c) / (len(c) - 1) for x in c]
    return st.mean(res)
sw_close, sw_non = pooled(True), pooled(False)
# pooled over paired season-s team-seasons only
def pooled_pairs(flag):
    res = []
    for p in pairs:
        c = [x for x, cl in ts[(p['team'], p['s'])] if cl == flag]
        if len(c) >= 2:
            m = st.mean(c); res += [(x - m) ** 2 * len(c) / (len(c) - 1) for x in c]
    return st.mean(res)

def calc(ps, s_c, s_n):
    d = np.array([p['close'] - p['all'] for p in ps]); obs = float(np.var(d, ddof=1))
    exp = []
    for p in ps:
        N = len(ts[(p['team'], p['s'])]); n = p['n']; f = (N - n) / N
        exp.append(f * f * (s_c / n + s_n / max(1, N - n)))
    exp = float(np.mean(exp)); tau2 = max(obs - exp, 1e-5)
    shr = np.array([p['all'] + (p['n'] * tau2 / (p['n'] * tau2 + s_c)) * (p['close'] - p['all']) for p in ps])
    y = np.array([p['y'] for p in ps]); a = np.array([p['all'] for p in ps])
    return obs, exp, tau2, float(np.corrcoef(shr, y)[0, 1] - np.corrcoef(a, y)[0, 1])

def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y)); return float(np.corrcoef(rx, ry)[0, 1])

obs, exp, tau2, dr = calc(pairs, sw_close, sw_non)
teams = sorted({p['team'] for p in pairs}); by = {t: [p for p in pairs if p['team'] == t] for t in teams}
rng = np.random.default_rng(20261216); B = []
for _ in range(2000):
    b = [p for i in rng.choice(len(teams), len(teams)) for p in by[teams[i]]]
    o, e, t, d = calc(b, sw_close, sw_non); B.append((o - e, d))
B = np.array(B)
y = np.array([p['y'] for p in pairs])
P, k = sh.preds(pairs, sw)
out = {
 'pairs': len(pairs), 'season_s_range': [min(p['s'] for p in pairs), max(p['s'] for p in pairs)],
 'seasons_loaded': sh.q1.SEASONS,
 'within_sd_close_pp_all_seasons': round(100 * sw_close ** .5, 2), 'within_sd_nonclose_pp_all_seasons': round(100 * sw_non ** .5, 2),
 'within_sd_close_pp_paired_s': round(100 * pooled_pairs(True) ** .5, 2), 'within_sd_nonclose_pp_paired_s': round(100 * pooled_pairs(False) ** .5, 2),
 'separate_variance_check': {'observed_pp2': round(1e4 * obs, 2), 'expected_noise_pp2': round(1e4 * exp, 2),
   'excess_pp2': round(1e4 * (obs - exp), 2), 'ci95_excess_pp2': [round(1e4 * float(np.percentile(B[:, 0], q)), 2) for q in (2.5, 97.5)],
   'tau_sd_pp': round(100 * tau2 ** .5, 2), 'r_shrink_minus_r_all': round(dr, 3),
   'ci95_r_diff': [round(float(np.percentile(B[:, 1], q)), 3) for q in (2.5, 97.5)]},
 'spearman_next_close': {m: round(spearman(v, y), 3) for m, v in P.items()},
}
(HERE / 'robustness.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
