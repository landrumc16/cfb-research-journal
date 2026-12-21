"""Post-hoc data-quality diagnostic (after the preregistered result; no verdict weight). Some team-game rows have
drive_plays far above plays (possible double-counted drives). (a) Share of eligible rows with drive_plays / plays > 1.2;
(b) the primary same-coach lag-1 r and split-half reliability recomputed excluding those rows; (c) the same with tempo
defined as drive_secs / drive_plays only on clean rows and as plays per game (an alternative pace measure).
Run: python3 -I research/autonomous/work/C-20261221T0010Z-Q-001-S2/posthoc_data_quality.py
"""
import gzip, importlib.util, json
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / 'tempo_vs_runshare.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bad = tot = 0
def season(s):
    global bad, tot
    by = defaultdict(list)
    for r in json.load(gzip.open(m.ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if not m.ok(r): continue
        tot += 1
        if r['off']['drive_plays'] / r['off']['plays'] > 1.2: bad += 1; continue
        by[m.c(r['team'])].append((r['date'], r['off']))
    out = {}
    for t, g in by.items():
        if len(g) < 6: continue
        g.sort(key=lambda x: x[0]); k = len(g) // 2
        f = lambda gs: {'tempo': sum(o['drive_secs'] for o in gs) / sum(o['drive_plays'] for o in gs),
                        'ppg': np.mean([o['plays'] for o in gs]), 'run': sum(o['rush'] for o in gs) / sum(o['rush'] + o['db'] for o in gs)}
        out[t] = {'full': f([o for _, o in g]), 'A': f([o for _, o in g[:k]]), 'B': f([o for _, o in g[k:]])}
    return out
D = {s: season(s) for s in m.SEASONS}; same = m.coaches()
pairs = [(D[s][t]['full'], D[s + 1][t]['full']) for s in m.SEASONS[:-1] for t in D[s] if t in D[s + 1] and same.get((t, s + 1)) is True]
lag = lambda k: round(m.r([a[k] for a, _ in pairs], [b[k] for _, b in pairs]), 3)
half = lambda k: round(m.r([D[s][t]['A'][k] for s in m.SEASONS for t in D[s]], [D[s][t]['B'][k] for s in m.SEASONS for t in D[s]]), 3)
out = {'note': 'post-hoc', 'rows_eligible': tot, 'rows_drive_plays_over_1_2x_plays': bad, 'share_bad': round(bad / tot, 3),
       'clean_rows_same_coach_pairs': len(pairs),
       'lag1_r_same_coach': {'tempo_secs_per_play': lag('tempo'), 'plays_per_game': lag('ppg'), 'run_share': lag('run')},
       'split_half_r': {'tempo_secs_per_play': half('tempo'), 'plays_per_game': half('ppg'), 'run_share': half('run')}}
(HERE / 'posthoc_data_quality.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
