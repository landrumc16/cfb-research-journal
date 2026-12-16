"""Post-hoc (after the preregistered result; no verdict weight). Confound check for P2: underdog wins are narrower on
average, and narrower wins may show fewer 'both' edges for any reason. Compare EX-only and SR-only shares between
underdog and favorite wins WITHIN final-margin bands (1-7, 8-14, 15+), and the band-weighted difference using the
underdog-win band mix. Run: python3 -I research/autonomous/work/C-20261216T0010Z-Q-012/posthoc_margin_bands.py
"""
import gzip, importlib.util, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / 'sr_vs_ex.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
games = [g for s in m.SEASONS for g in m.season(s)]
margin = {}
for s in m.SEASONS:
    for r in json.load(gzip.open(m.ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        margin[(s, r['game_id'])] = abs(r['pf'] - r['pa'])
rows = []
for g in games:
    if g['exp'] is None or abs(g['exp']) < 0.5:
        continue
    fav_won = (g['win'] == 1) == (g['exp'] > 0); sgn = 1 if g['win'] == 1 else -1
    w_sr, w_ex = sgn * g['sr'] > 0, sgn * g['ex'] > 0
    mg = margin[(g['season'], g['gid'])]
    rows.append({'ud': not fav_won, 'band': '1-7' if mg <= 7 else '8-14' if mg <= 14 else '15+',
                 'ex_only': w_ex and not w_sr, 'sr_only': w_sr and not w_ex})
out = {'note': 'post-hoc', 'bands': {}}
wd_ex = wd_sr = 0; nud = sum(r['ud'] for r in rows)
for b in ('1-7', '8-14', '15+'):
    ud = [r for r in rows if r['ud'] and r['band'] == b]; fv = [r for r in rows if not r['ud'] and r['band'] == b]
    e = np.mean([r['ex_only'] for r in ud]) - np.mean([r['ex_only'] for r in fv])
    s_ = np.mean([r['sr_only'] for r in ud]) - np.mean([r['sr_only'] for r in fv])
    out['bands'][b] = {'n_underdog_wins': len(ud), 'n_favorite_wins': len(fv),
                       'ex_only_underdog_vs_favorite': [round(float(np.mean([r['ex_only'] for r in ud])), 3), round(float(np.mean([r['ex_only'] for r in fv])), 3)],
                       'sr_only_underdog_vs_favorite': [round(float(np.mean([r['sr_only'] for r in ud])), 3), round(float(np.mean([r['sr_only'] for r in fv])), 3)]}
    wd_ex += len(ud) / nud * e; wd_sr += len(ud) / nud * s_
out['band_weighted_delta_ex_only'] = round(float(wd_ex), 4); out['band_weighted_delta_sr_only'] = round(float(wd_sr), 4)
(HERE / 'posthoc_margin_bands.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
