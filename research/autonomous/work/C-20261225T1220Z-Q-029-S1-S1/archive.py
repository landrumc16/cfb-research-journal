"""C-20261225T1220Z-Q-029-S1-S1: are per-game production forecasts retained for 2017-2024, and, as a partial check,
do the archived 2026 forecasts understate power teams against Group of Five opponents? Preregistered in
preregistration.md. research-paired-predictions is not read here. Regular season only; 2025 never opened.
Run from repo root: python3 -I research/autonomous/work/C-20261225T1220Z-Q-029-S1-S1/archive.py
"""
import gzip, json, re
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
G5 = {'American Athletic', 'Conference USA', 'Mid-American', 'Mountain West', 'Sun Belt'}
# inventory: files whose names suggest per-game forecasts, with the seasons they name
inv = sorted(str(p.relative_to(ROOT)) for d in ('data', 'research') for p in (ROOT / d).rglob('*')
             if p.is_file() and 'autonomous' not in p.parts and re.search(r'forecast|predict|pregame|backtest', p.name, re.I))
fc = json.load(open(ROOT / 'data/pregame-2026-history.json'))
tg = {}
for r in json.load(gzip.open(ROOT / 'research/v8/team-games/2026.json.gz'))['rows']:
    if r['season_type'] == 'regular' and r['team_fbs'] and r['opp_fbs']: tg[(str(r['game_id']), r['team'])] = r
power = {}
for r in json.load(gzip.open(ROOT / 'research/v8/challenger-features.json.gz'))['records']:
    if r['season'] == 2026: power[r['home']] = bool(r['home_power']); power[r['away']] = bool(r['away_power'])
sel, weeks, fbs = [], Counter(), 0
for gid, f in fc.items():
    h, a = tg.get((str(gid), f['home'])), tg.get((str(gid), f['away']))
    if not h or not a: continue
    fbs += 1
    if h['team_conf'] == a['team_conf'] or f['home'] not in power or f['away'] not in power or power[f['home']] == power[f['away']]: continue
    sg = 1 if power[f['home']] else -1; oc = a['team_conf'] if sg == 1 else h['team_conf']
    if oc not in G5: continue
    weeks[f['week']] += 1
    sel.append(sg * ((h['pf'] - h['pa']) - f['home_margin']))
out = {'inventory_files': inv, 'archive_2026_forecasts': len(fc), 'archive_2026_weeks': sorted(Counter(f['week'] for f in fc.values()).items()),
       'archive_2026_fbs_vs_fbs_regular_matched': fbs, 'power_vs_g5_games': len(sel), 'power_vs_g5_by_week': sorted(weeks.items())}
if len(sel) >= 30:
    rng = np.random.default_rng(20261225); v = np.array(sel); B = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    lo, hi = np.percentile(B, [2.5, 97.5]); out |= {'M': round(float(v.mean()), 2), 'ci95': [round(float(lo), 2), round(float(hi), 2)],
                                                   'partial_verdict': 'supported' if lo > 0 else 'contradicted' if hi < 0 else 'inconclusive'}
else:
    out['partial_verdict'] = 'suspended (fewer than 30 games; residual not computed)'
(HERE / 'archive.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
