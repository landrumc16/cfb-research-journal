"""C-20261217T0010Z-Q-025: which retained sources hold retrospective or archived model win probabilities by week?
Coverage inventory only: counts games by week per source; reads no outcome field and computes no accuracy. Rows of
season 2025 are dropped on load and never counted (R-2025-W6-14); postseason is not separated here because no
accuracy is computed. Run from the repository root: python3 -I research/autonomous/work/C-20261217T0010Z-Q-025/coverage.py
"""
import gzip, hashlib, json
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
wk = lambda it: {str(k): v for k, v in sorted(Counter(it).items())}
out = {'inventory_only': True, 'sources': {}}
p = 'research/v8/challenger-features.json.gz'
recs = [r for r in json.load(gzip.open(ROOT / p))['records'] if r['season'] != 2025]
out['sources'][p] = {'what': 'incumbent-method retrospective replay rating gap (x.gap) per game, v8; eligibility >= 3 prior FBS games',
                     'seasons': sorted({r['season'] for r in recs}), 'games_by_week': wk(r['week'] for r in recs),
                     'games_weeks_1_4': sum(r['week'] <= 4 for r in recs), 'sha256': sha(p)}
p = 'research/v6/research-paired-predictions.json.gz'
rows = [r for r in json.load(gzip.open(ROOT / p)) if r['season'] != 2025]
out['sources'][p] = {'what': "v6 'reference_probability' from a model on lagged completed prior-season results only (no in-season updating; research/v6/prediction-research.json protocol)",
                     'seasons': sorted({r['season'] for r in rows}), 'games_by_week': wk(r['week'] for r in rows), 'sha256': sha(p)}
p = 'data/pregame-2026-history.json'
fc = json.load(open(ROOT / p))
out['sources'][p] = {'what': 'archived 2026 production forecasts', 'by_source_week': {f'{s}|{w}': n for (s, w), n in sorted(Counter((f.get('source'), f.get('week')) for f in fc.values()).items(), key=str)}, 'sha256': sha(p)}
for s in (2017, 2018, 2019, 2020, 2022, 2023, 2024):
    p = f'research/v10/reconstruction/expanded/pregame-{s}.json.gz'
    a = json.load(gzip.open(ROOT / p))['assessments']
    out['sources'][p] = {'what': 'reconstructed pregame assessments (v10), not archived', 'games_by_week': wk(r['week'] for r in a), 'sha256': sha(p)}
out['production_model_code_in_workspace'] = (ROOT / 'src').exists()
(HERE / 'coverage.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: ({kk: {x: y for x, y in vv.items() if x != 'sha256'} for kk, vv in v.items()} if k == 'sources' else v) for k, v in out.items()}, indent=1))
