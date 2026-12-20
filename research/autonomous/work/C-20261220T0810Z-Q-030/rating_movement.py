"""Q-030: how much 2026 week-to-week rating-order movement occurs between teams already within the ratings' uncertainty,
and how stable are rating tiers week to week? Preregistered in preregistration.md (commit 4e7bcd3d, pushed before
analysis). 2026 only (2016-2024 not retained); regular season only (R-POST); no 2025 data. Run from the repository root:
    python3 -I research/autonomous/work/C-20261220T0810Z-Q-030/rating_movement.py
"""
import gzip, json, re
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
WEEKS = [4, 5, 6, 7, 9, 10, 11, 12, 13]


def history():
    S = {s['title']: s['cells'] for s in json.load(gzip.open(ROOT / 'research/archive/legacy-spreadsheet/workbook-snapshot-2026-11-29.json.gz'))['sheets']}
    rows = defaultdict(dict)
    for k, v in S['RatingHistory'].items():
        m = re.fullmatch(r'([A-Z]+)(\d+)', k)
        if m and int(m.group(2)) >= 4: rows[int(m.group(2))][m.group(1)] = v.get('v')
    H = defaultdict(dict)
    for r in rows.values():
        if isinstance(r.get('A'), (int, float)) and isinstance(r.get('B'), str) and isinstance(r.get('C'), (int, float)):
            H[int(r['A'])][r['B']] = float(r['C'])
    return H


def main():
    H = history(); d = json.load(open(ROOT / 'data/season-2026-report.json'))
    final = {r['team']: r['rating'] for r in d['rankings']}; hfa = d['model_metadata']['home_field_advantage']
    res, played = [], defaultdict(lambda: defaultdict(int))
    for g in d['schedule']:
        if not g.get('completed'): continue
        for t in (g['home'], g['away']):
            for w in WEEKS:
                if g['week'] <= w: played[t][w] += 1
        if g['home'] in final and g['away'] in final:
            res.append(g['home_score'] - g['away_score'] - (final[g['home']] - final[g['away']] + (0 if g.get('neutral_site') else hfa)))
    s = float(np.std(res, ddof=1))
    unmatched = sorted({t for w in WEEKS for t in H[w] if t not in played})
    se = lambda t, w: s / np.sqrt(played[t][w]) if played[t][w] >= 3 else None
    flips = []; top_moves = []; tiers_kept = []
    for w0, w1 in zip(WEEKS, WEEKS[1:]):
        T = [t for t in H[w0] if t in H[w1] and se(t, w0)]
        for a, b in combinations(T, 2):
            if (H[w0][a] - H[w0][b]) * (H[w1][a] - H[w1][b]) < 0:
                sd = np.sqrt(se(a, w0) ** 2 + se(b, w0) ** 2)
                flips.append({'iv': f'{w0}-{w1}', 'a': a, 'b': b, 'within': bool(abs(H[w0][a] - H[w0][b]) < 1.96 * sd)})
        o0 = sorted(T, key=lambda t: -H[w0][t]); o1 = sorted(T, key=lambda t: -H[w1][t]); r1 = {t: i for i, t in enumerate(o1)}
        top_moves += [abs(i - r1[t]) >= 3 for i, t in enumerate(o0[:25])]
        def tiers(order, w):
            lab, k, top = {}, 0, order[0]
            for t in order:
                if H[w][top] - H[w][t] > 1.96 * np.sqrt(se(top, w) ** 2 + se(t, w) ** 2): k += 1; top = t
                lab[t] = k
            return lab
        l0, l1 = tiers(o0, w0), tiers(o1, w1)
        tiers_kept.append({'iv': f'{w0}-{w1}', 'teams': len(T), 'tiers_w0': max(l0.values()) + 1, 'same_tier_share': round(float(np.mean([l0[t] == l1[t] for t in T])), 3)})
    share = float(np.mean([f['within'] for f in flips]))
    teams = sorted({f['a'] for f in flips} | {f['b'] for f in flips}); rng = np.random.default_rng(20261220); B = []
    for _ in range(2000):
        pick = set(teams[i] for i in rng.integers(0, len(teams), len(teams)))
        sub = [f['within'] for f in flips if f['a'] in pick and f['b'] in pick]
        if sub: B.append(np.mean(sub))
    ci = [round(float(np.percentile(B, q)), 3) for q in (2.5, 97.5)]
    verdict = 'supported' if share >= 0.8 and ci[0] > 0.5 else 'contradicted' if ci[1] < 0.5 else 'inconclusive'
    by_iv = defaultdict(list)
    for f in flips: by_iv[f['iv']].append(f['within'])
    doc = {'question': 'Q-030', 'source': 'workbook RatingHistory (2026 weekly production ratings) + data/season-2026-report.json',
           'weeks_used': WEEKS, 'order_basis': 'rating (weekly rank scores not retained)', 'residual_sd_points': round(s, 2),
           'names_unmatched_to_schedule': unmatched, 'flips': len(flips), 'share_within_uncertainty': round(share, 3), 'ci95': ci,
           'preregistered_verdict': verdict,
           'by_interval': {k: {'flips': len(v), 'within_share': round(float(np.mean(v)), 3)} for k, v in by_iv.items()},
           'top25_share_moving_3plus': round(float(np.mean(top_moves)), 3), 'tiers': tiers_kept,
           'not_retained': '2016-2024 weekly ratings and season-to-season tiers [U]'}
    (HERE / 'rating_movement.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
