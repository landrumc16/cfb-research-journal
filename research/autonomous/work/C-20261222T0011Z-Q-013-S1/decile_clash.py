"""C-20261216T0408Z-Q-013-S1: extra efficiency loss for extreme pass-heavy offenses against extreme pass rushes?
Preregistered in preregistration.md (commit bf579b1c, pushed before analysis). Reuses C-20261216T0408Z-Q-013's
season_rows(). Regular season only (R-POST); 2025 never loaded (R-2025-W6-14). Run from the repository root:
    python3 -I research/autonomous/work/C-20261222T0011Z-Q-013-S1/decile_clash.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q13', ROOT / 'research/autonomous/work/C-20261216T0408Z-Q-013/sack_clash.py')
q13 = importlib.util.module_from_spec(spec); spec.loader.exec_module(q13)


def main():
    rows = []
    for s in q13.SEASONS:
        rs = q13.season_rows(s)
        dates = {r['game_id']: r['date'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']}
        ds = np.array([r['db_share'] for r in rs]); sk = np.array([r['sack_rate'] for r in rs])
        lo, hi = np.percentile(ds, [10, 90]); skhi = np.percentile(sk, 90)
        med = np.median([np.datetime64(dates[r['game_id']][:10]).astype('int64') for r in rs])
        for r in rs:
            r['d_style'] = 'pass' if r['db_share'] >= hi else 'run' if r['db_share'] <= lo else 'mid'
            r['d_hisack'] = bool(r['sack_rate'] >= skhi)
            r['sack_resid'] = r['game_sack_rate'] - r['exp_sack_rate']
            r['late'] = bool(np.datetime64(dates[r['game_id']][:10]).astype('int64') > med)
        rows += rs
    def did(rs, k):
        mm = lambda st, hs: np.nanmean([r[k] for r in rs if r['d_style'] == st and r['d_hisack'] == hs])
        return (mm('pass', True) - mm('pass', False)) - (mm('run', True) - mm('run', False))
    def boot(rs, k):
        by = defaultdict(list)
        for r in rs: by[(r['season'], r['game_id'])].append(r)
        keys = sorted(by); rng = np.random.default_rng(20261222); B = []
        for _ in range(2000): B.append(did([r for i in rng.integers(0, len(keys), len(keys)) for r in by[keys[i]]], k))
        return round(float(did(rs, k)), 4), [round(float(np.nanpercentile(B, q)), 4) for q in (2.5, 97.5)]
    d, ci = boot(rows, 'resid_sr')
    verdict = 'supported' if ci[1] < 0 and d <= -0.015 else 'mixed' if ci[1] < 0 else 'contradicted' if ci[0] > -0.015 else 'inconclusive'
    cells = {f'{st}_{"hisack" if hs else "other"}': sum(1 for r in rows if r['d_style'] == st and r['d_hisack'] == hs) for st in ('pass', 'run') for hs in (True, False)}
    db, sk_, late = boot(rows, 'resid_db'), boot(rows, 'sack_resid'), boot([r for r in rows if r['late']], 'resid_sr')
    doc = {'question': 'C-20261216T0408Z-Q-013-S1', 'offense_games': len(rows), 'cells': cells,
           'did_success_rate': d, 'ci95': ci, 'preregistered_verdict': verdict,
           'descriptive': {'did_dropback_success': {'did': db[0], 'ci95': db[1]}, 'did_sacks_per_dropback': {'did': sk_[0], 'ci95': sk_[1]},
                           'did_success_rate_later_season': {'n': int(sum(bool(r['late']) for r in rows)), 'did': late[0], 'ci95': late[1]}},
           'excluded': ['postseason (R-POST)', '2025 (R-2025-W6-14)']}
    (HERE / 'decile_clash.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
