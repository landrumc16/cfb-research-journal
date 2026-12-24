"""C-20261224T2014Z-Q-033-S1: is the replay's power-side residual vs Group of Five concentrated late in close games?
Preregistered in preregistration.md. Imports C-20261224T1608Z-Q-033/st_gap.py's rows, calibration and selection
(not its output). late_* fields = 4th quarter/OT within 8 points only. Regular season 2017-2024; 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261224T2014Z-Q-033-S1/late.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261224T1608Z-Q-033/st_gap.py'
code = src.read_text().split('\nby_season = defaultdict(list)')[0]; assert "(HERE / 'st_gap.json')" not in code
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
rows, calib, select, tg = g['rows'], g['calib'], g['select'], g['tg']
season_tot = defaultdict(lambda: np.zeros(4))  # late_succ, late_plays, succ, plays over FBS-vs-FBS regular games
for (s, gid, t), r in tg.items():
    o = r.get('off')
    if o: season_tot[(s, t)] += [o['late_succ'], o['late_plays'], o['succ'], o['plays']]
def excess(s, gid, t):
    r = tg[(s, gid, t)]; o = r.get('off')
    if not o: return None
    v = np.array([o['late_succ'], o['late_plays'], o['succ'], o['plays']], float); rest = season_tot[(s, t)] - v
    if rest[1] <= 0 or rest[3] <= 0 or v[3] <= 0: return None
    late = (v[0] / v[1] - rest[0] / rest[1]) if v[1] > 0 else None
    return late, v[2] / v[3] - rest[2] / rest[3], v[1]
gid_of = {}
for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records']:
    if 2017 <= r['season'] <= 2024: gid_of[(r['season'], r['home'], r['away'], r['week'])] = str(r['game_id'])
def build(rs, thr):
    e = calib(rs); out = []
    for i, sg, _, _ in select(rs):
        r = rs[i]; gid = gid_of[(r['s'], r['home'], r['away'], r['w'])]
        P, O = (r['home'], r['away']) if sg == 1 else (r['away'], r['home'])
        xp, xo = excess(r['s'], gid, P), excess(r['s'], gid, O)
        close = bool(xp and xo and xp[2] >= thr and xo[2] >= thr and xp[0] is not None and xo[0] is not None)
        out.append({'s': r['s'], 'res': sg * e[i], 'close': close,
                    'D_late': (xp[0] - xo[0]) if close else None, 'D_all': (xp[1] - xo[1]) if (xp and xo) else None})
    return out
def summ(rs, thr):
    B = build(rs, thr); Q = [b for b in B if b['close']]
    tot = sum(b['res'] for b in B)
    return {'n_selected': len(B), 'n_close_late': len(Q),
            'C': float(np.mean([b['D_late'] - b['D_all'] for b in Q])) if Q else None,
            'D_late': float(np.mean([b['D_late'] for b in Q])) if Q else None, 'D_all_close': float(np.mean([b['D_all'] for b in Q])) if Q else None,
            'D_all_all': float(np.mean([b['D_all'] for b in B if b['D_all'] is not None])),
            'res_close': float(np.mean([b['res'] for b in Q])) if Q else None, 'res_other': float(np.mean([b['res'] for b in B if not b['close']])),
            'share_of_total_residual_close': float(sum(b['res'] for b in Q) / tot) if tot else None, 'res_all': float(np.mean([b['res'] for b in B]))}
by_season = defaultdict(list)
for r in rows: by_season[r['s']].append(r)
seasons = sorted(by_season)
def boot(thr):
    rng = np.random.default_rng(20261224); acc = defaultdict(list)
    for _ in range(2000):
        rs = [r for i in rng.integers(0, len(seasons), len(seasons)) for r in by_season[seasons[i]]]
        for k, v in summ(rs, thr).items():
            if isinstance(v, float): acc[k].append(v)
    return {k: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)] for k, v in acc.items()}
def block(thr):
    pt = summ(rows, thr); ci = boot(thr)
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in pt.items()} | {'ci95': ci}
prim = block(5)
if prim['n_close_late'] < 30: verdict = 'suspended'
else:
    lo, hi = prim['ci95']['C']; verdict = 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'
out = {'primary_late_plays_ge_5': prim, 'preregistered_verdict': verdict, 'secondary_d_late_plays_ge_1': block(1),
       'note': 'late_* = 4th quarter or OT within 8 points; success-rate units are proportions (0.05 = 5 percentage points)'}
(HERE / 'late.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
