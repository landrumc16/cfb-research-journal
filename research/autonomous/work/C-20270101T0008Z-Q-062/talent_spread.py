"""C-20270101T0008Z-Q-062: between-conference spread of four-class blue-chip share, 2019-2024 and 2026, and its
relation to the between-conference rating spread from C-20261231T1212Z-Q-057-S1. Reuses blue4() (with aliases) from
C-20261229T1215Z-Q-050/departures.py. League level only; 2025 never opened. Preregistered in preregistration.md.
Run from the repository root: python3 -I research/autonomous/work/C-20270101T0008Z-Q-062/talent_spread.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
src = ROOT / 'research/autonomous/work/C-20261229T1215Z-Q-050/departures.py'
code = src.read_text().split('\npower = {}')[0]
g = {'__file__': str(src), '__name__': 'reuse'}; exec(compile(code, str(src), 'exec'), g)
blue4 = g['blue4']; S = list(range(2019, 2025)) + [2026]
def groups(s):
    assert s != 2025
    K = {r['team']: r['team_conf'] for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows'] if r['team_fbs']}
    by = defaultdict(list); miss = 0
    for t, c in K.items():
        if c == 'FBS Independents': continue
        b = blue4(t, s)
        if b is None: miss += 1; continue
        by[c].append(b)
    return {c: v for c, v in by.items() if len(v) >= 8}, miss
def spread(by):
    m = np.array([np.mean(v) for v in by.values()]); w = np.array([len(v) for v in by.values()], float); mu = (m * w).sum() / w.sum()
    return float(np.sqrt((w * (m - mu) ** 2).sum() / w.sum()))
out = {'by_season': {}}; GR = {}
for s in S:
    by, miss = groups(s); GR[s] = by
    out['by_season'][s] = {'sd_conf_mean_blue4': round(spread(by), 3), 'conferences': len(by), 'teams': sum(len(v) for v in by.values()), 'teams_missing_blue4': miss}
def boot(by, seed=20270101):
    rng = np.random.default_rng(seed); B = []
    for _ in range(2000):
        B.append(spread({c: list(np.array(v)[rng.integers(0, len(v), len(v))]) for c, v in by.items()}))
    return [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
ci26, ci24 = boot(GR[2026]), boot(GR[2024])
mx = max(out['by_season'][s]['sd_conf_mean_blue4'] for s in range(2019, 2024))
v26, v24 = out['by_season'][2026]['sd_conf_mean_blue4'], out['by_season'][2024]['sd_conf_mean_blue4']
verdict = 'supported' if v24 > mx and v26 > mx and ci26[0] > mx else 'contradicted' if v26 <= mx else 'inconclusive'
cs = json.load(open(ROOT / 'research/autonomous/work/C-20261231T1212Z-Q-057-S1/conf_spread.json'))['by_penalty']['1.0']['by_season']
rs = [cs[str(s)]['B_corrected'] for s in S]; ts = [out['by_season'][s]['sd_conf_mean_blue4'] for s in S]
out |= {'max_2019_2023': mx, 'ci95_2026': ci26, 'ci95_2024': ci24, 'preregistered_verdict': verdict,
        'corr_talent_spread_vs_rating_spread_7_seasons': round(float(np.corrcoef(ts, rs)[0, 1]), 3), 'rating_spread_pen1_corrected': {s: round(cs[str(s)]['B_corrected'], 3) for s in S}}
(HERE / 'talent_spread.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
