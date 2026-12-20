"""Post-hoc diagnostic (after the preregistered result; no verdict weight). How many cross-conference games link the
conferences in the weeks >= 10 rating reconstruction, per season? Conference offsets in R_s are identified only by these. Regular-season games only (joined to team-game rows), as in the analysis.
Run: python3 -I research/autonomous/work/C-20261220T0009Z-Q-029/posthoc_identification.py
"""
import importlib.util, json, gzip
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / 'conference_exposure.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
feats = [r for r in json.load(gzip.open(m.ROOT / 'research/v8/challenger-features.json.gz'))['records'] if r['season'] != 2025]
out = {'note': 'post-hoc'}
for s in range(2016, 2024):
    tg = m.games(s); cs = m.conf_of(tg)
    late = [r for r in feats if r['season'] == s and r['week'] >= 10 and r['x'].get('gap') is not None and str(r['game_id']) in tg]
    allw = [r for r in feats if r['season'] == s and r['x'].get('gap') is not None and str(r['game_id']) in tg]
    x = lambda rs: sum(1 for r in rs if cs.get(r['home']) and cs.get(r['away']) and cs[r['home']] != cs[r['away']])
    out[s] = {'late_games': len(late), 'late_cross_conf': x(late), 'all_week4plus_games': len(allw), 'all_week4plus_cross_conf': x(allw)}
(HERE / 'posthoc_identification.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
