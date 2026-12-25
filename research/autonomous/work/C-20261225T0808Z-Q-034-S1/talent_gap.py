"""C-20261225T0808Z-Q-034-S1: does the v8 replay's pregame gap under-weight roster talent? Residuals from the Q-033
calibration (st_gap.py rows and calib reused) regressed on the four-class blue-chip gap, 2019-2024 weeks 4-14.
Regular season only; 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20261225T0808Z-Q-034-S1/talent_gap.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]
assert '.write_text(' not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, calib, G5 = g['rows'], g['calib'], g['G5']
fnd = {(r['team'], r['season']): r for r in json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']}
def blue4(t, s):
    cls = [((fnd.get((t, y)) or {}).get('recruiting') or {}) for y in range(s - 3, s + 1)]
    if any(c.get('blue_chip_share') is None or not c.get('players') for c in cls): return None
    return 100 * sum(c['blue_chip_share'] * c['players'] for c in cls) / sum(c['players'] for c in cls)
for r in rows:
    bh, ba = (blue4(r['home'], r['s']), blue4(r['away'], r['s'])) if r['s'] >= 2019 else (None, None)
    r['T'] = None if None in (bh, ba) else bh - ba
def analyse(rs):
    e = calib(rs)
    idx = [i for i, r in enumerate(rs) if r['s'] >= 2019 and 4 <= r['w'] <= 14 and r['T'] is not None]
    T = np.array([rs[i]['T'] for i in idx]); E = np.array([e[i] for i in idx])
    b = np.linalg.lstsq(np.c_[np.ones(len(T)), T], E, rcond=None)[0]
    sc = [i for i in idx if rs[i]['hc'] == rs[i]['ac']]
    bsc = np.linalg.lstsq(np.c_[np.ones(len(sc)), [rs[i]['T'] for i in sc]], np.array([e[i] for i in sc]), rcond=None)[0]
    pn = [(i, 1 if rs[i]['hp'] else -1) for i in idx if rs[i]['hc'] != rs[i]['ac'] and rs[i]['hp'] != rs[i]['ap']]
    pg = [(i, sg) for i, sg in pn if (rs[i]['ac'] if sg == 1 else rs[i]['hc']) in G5]
    M = lambda S: float(np.mean([sg * e[i] for i, sg in S])) if S else None
    Madj = lambda S: float(np.mean([sg * (e[i] - b[1] * rs[i]['T']) for i, sg in S])) if S else None
    Tm = lambda S: float(np.mean([sg * rs[i]['T'] for i, sg in S])) if S else None
    return {'n_games': len(idx), 'coef_per_10pp': float(b[1] * 10), 'coef_same_conf_per_10pp': float(bsc[1] * 10), 'n_same_conf': len(sc),
            'n_power_nonpower': len(pn), 'M_power_nonpower': M(pn), 'M_power_nonpower_talent_adjusted': Madj(pn), 'mean_talent_gap_power_nonpower': Tm(pn),
            'n_power_g5': len(pg), 'M_power_g5': M(pg), 'M_power_g5_talent_adjusted': Madj(pg), 'mean_talent_gap_power_g5': Tm(pg)}
base = analyse(rows)
by = defaultdict(list)
for r in rows: by[r['s']].append(r)
ss = sorted(by); rng = np.random.default_rng(20261225); B = defaultdict(list)
for _ in range(2000):
    a = analyse([r for k in rng.integers(0, len(ss), len(ss)) for r in by[ss[k]]])
    for k, v in a.items():
        if isinstance(v, float): B[k].append(v)
out = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in base.items()}
out['ci95'] = {k: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)] for k, v in B.items()}
lo, hi = out['ci95']['coef_per_10pp']
out['preregistered_verdict'] = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
(HERE / 'talent_gap.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
