"""C-20261222T0810Z-Q-019 (descriptive, no hypothesis test): Iowa's regular-season offensive profile by season,
2016-2024 and 2026 (2025 never loaded, R-2025-W6-14; postseason excluded, R-POST), from
research/v10/identity/portability_study.py season_table: game-state-adjusted run share, and opponent-adjusted
passing (dropback) success, rushing success and points per drive, as within-season FBS percentiles.
Run from the repository root: python3 -I research/autonomous/work/C-20261222T0810Z-Q-019/iowa_profile.py
"""
import importlib.util, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('ps', ROOT / 'research/v10/identity/portability_study.py')
ps = importlib.util.module_from_spec(spec); spec.loader.exec_module(ps)
_load = ps.load
def load(season):
    assert season != 2025
    return [r for r in _load(season) if r.get('season_type') == 'regular']
ps.load = load
out = {}
for s in [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2026]:
    t = ps.season_table(s)[0].get('Iowa')
    if t: out[s] = {k: t.get(k) for k in ('run_share_gs_pct', 'pass_sr_adj_pct', 'rush_sr_adj_pct', 'ppd_adj_pct')}
(HERE / 'iowa_profile.json').write_text(json.dumps({'team': 'Iowa', 'note': 'percentiles within season (higher = more run-heavy / better)', 'by_season': out}, indent=1) + '\n')
print(json.dumps(out, indent=1))
