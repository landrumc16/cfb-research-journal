"""C-20261214T0202Z-Q-001-S2: is season-to-season tempo more or less noise-dominated than run share under an unchanged
head coach? Preregistered in preregistration.md (commit 13cbf3ce, pushed before analysis). Pairs 2016->17 ... 2023->24;
2025 never loaded (R-2025-W6-14); regular season only (R-POST). Run from the repository root:
    python3 -I research/autonomous/work/C-20261221T0010Z-Q-001-S2/tempo_vs_runshare.py
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
SEASONS = list(range(2016, 2025))
ALIAS = {'App State': 'Appalachian State', 'Miami': 'Miami (FL)', 'Sam Houston': 'Sam Houston State', 'UL Monroe': 'ULM'}
c = lambda t: ALIAS.get(t, t)


def ok(r):
    o = r.get('off') or {}
    return (r.get('season_type') == 'regular' and r.get('team_fbs') and r.get('opp_fbs') and r.get('has_plays')
            and (o.get('rush') or 0) + (o.get('db') or 0) >= 30 and o.get('drive_plays'))


def agg(gs):
    return {'tempo': sum(o['drive_secs'] for o in gs) / sum(o['drive_plays'] for o in gs),
            'run': sum(o['rush'] for o in gs) / sum(o['rush'] + o['db'] for o in gs)}


def season(s):
    assert s != 2025
    by = defaultdict(list)
    for r in json.load(gzip.open(ROOT / f'research/v8/team-games/{s}.json.gz'))['rows']:
        if ok(r): by[c(r['team'])].append((r['date'], r['off']))
    out = {}
    for t, g in by.items():
        if len(g) < 6: continue
        g.sort(key=lambda x: x[0]); k = len(g) // 2
        out[t] = {'full': agg([o for _, o in g]), 'A': agg([o for _, o in g[:k]]), 'B': agg([o for _, o in g[k:]])}
    return out


def coaches():
    F = json.load(gzip.open(ROOT / 'research/v6/foundation.json.gz'))['team_seasons']
    return {(c(r['team']), r['season']): (r.get('coaching') or {}).get('same_dominant_coach_as_prior_season') for r in F}


def r(x, y): return float(np.corrcoef(x, y)[0, 1])


def main():
    D = {s: season(s) for s in SEASONS}; same = coaches()
    pairs = [{'team': t, 's': s, 'T0': D[s][t]['full']['tempo'], 'T1': D[s + 1][t]['full']['tempo'],
              'R0': D[s][t]['full']['run'], 'R1': D[s + 1][t]['full']['run'], 'same': same.get((t, s + 1))}
             for s in SEASONS[:-1] for t in D[s] if t in D[s + 1]]
    def stats(ps):
        a = lambda k: np.array([p[k] for p in ps])
        return r(a('T0'), a('T1')), r(a('R0'), a('R1'))
    def boot(ps):
        by = defaultdict(list)
        for p in ps: by[p['team']].append(p)
        teams = sorted(by); rng = np.random.default_rng(20261221); B = []
        for _ in range(2000):
            b = [p for i in rng.integers(0, len(teams), len(teams)) for p in by[teams[i]]]
            rt, rr = stats(b); B.append((rt - rr, rt, rr))
        B = np.array(B); return [[round(float(np.percentile(B[:, j], q)), 3) for q in (2.5, 97.5)] for j in range(3)]
    sp = [p for p in pairs if p['same'] is True]; cp = [p for p in pairs if p['same'] is False]
    rt, rr = stats(sp); ci = boot(sp); Dv = rt - rr
    verdict = 'supported' if ci[0][0] > 0 else 'contradicted' if ci[0][1] < 0 else 'inconclusive'
    # within-season split-half reliability (Spearman-Brown)
    def rel(key):
        x = [D[s][t]['A'][key] for s in SEASONS for t in D[s]]; y = [D[s][t]['B'][key] for s in SEASONS for t in D[s]]
        rh = r(x, y); return round(rh, 3), round(2 * rh / (1 + rh), 3)
    rtc, rrc = stats(cp); no20 = [p for p in sp if p['s'] not in (2019, 2020)]; rtn, rrn = stats(no20)
    doc = {'question': 'C-20261214T0202Z-Q-001-S2', 'pairs_same_coach': len(sp), 'pairs_changed_coach': len(cp),
           'excluded': ['2025 (R-2025-W6-14)', 'postseason (R-POST)'],
           'same_coach': {'r_tempo': round(rt, 3), 'ci_tempo': ci[1], 'r_run_share': round(rr, 3), 'ci_run': ci[2],
                          'D_tempo_minus_run': round(Dv, 3), 'ci95_D': ci[0]},
           'preregistered_verdict': verdict,
           'descriptive': {'changed_coach': {'r_tempo': round(rtc, 3), 'r_run_share': round(rrc, 3)},
                           'same_coach_without_2020_pairs': {'n': len(no20), 'r_tempo': round(rtn, 3), 'r_run_share': round(rrn, 3)},
                           'split_half_reliability': {'tempo_half_r_and_full_season': rel('tempo'), 'run_share_half_r_and_full_season': rel('run')}}}
    (HERE / 'tempo_vs_runshare.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
