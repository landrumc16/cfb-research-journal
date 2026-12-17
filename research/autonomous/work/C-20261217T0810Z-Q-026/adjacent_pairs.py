"""Q-026: what decides the order of adjacent teams in the published 2026 rankings, and how often is it within the
components' uncertainty? Preregistered in preregistration.md (commit 1740bc84, pushed before analysis).
Reads data/season-2026-report.json (production overlay). Completed games only (no postseason completed in the file);
2025 not loaded. Run from the repository root:
    python3 -I research/autonomous/work/C-20261217T0810Z-Q-026/adjacent_pairs.py
"""
import json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent


def main():
    d = json.load(open(ROOT / 'data/season-2026-report.json'))
    rk = sorted(d['rankings'], key=lambda r: r['rank'])
    team = {r['team']: r for r in rk}
    hfa = d['model_metadata']['home_field_advantage']
    res, n = [], defaultdict(int)
    for g in d['schedule']:
        if not g.get('completed') or g['home'] not in team or g['away'] not in team:
            continue
        exp = team[g['home']]['rating'] - team[g['away']]['rating'] + (0 if g.get('neutral_site') else hfa)
        res.append(g['home_score'] - g['away_score'] - exp); n[g['home']] += 1; n[g['away']] += 1
    s = float(np.std(res, ddof=1))
    rat = np.array([r['rating'] for r in rk]); rc = np.array([r['ranking_explanation']['rating_contribution'] for r in rk])
    k = float(np.polyfit(rat, rc, 1)[0])
    se = {r['team']: s / np.sqrt(n[r['team']]) for r in rk}
    pairs = []
    for h, l in zip(rk, rk[1:]):
        eh, el = h['ranking_explanation'], l['ranking_explanation']
        dw = eh['wins_contribution'] - el['wins_contribution']; dr = eh['rating_contribution'] - el['rating_contribution']
        dt = eh['tie_break_contribution'] - el['tie_break_contribution']; D = dw + dr + dt
        sed = k * np.sqrt(se[h['team']] ** 2 + se[l['team']] ** 2)
        if dr > 0 and dw <= 0: cat = 'rating decided'
        elif dw > 0 and dr <= 0: cat = 'wins decided'
        elif dw > 0 and dr > 0: cat = 'both, rating led' if dr >= dw else 'both, wins led'
        elif D > 0: cat = 'tie-break'
        else: cat = 'order not explained by components'
        pairs.append({'rank': h['rank'], 'higher': h['team'], 'lower': l['team'], 'D': round(D, 4), 'D_wins': round(dw, 4),
                      'D_rating': round(dr, 4), 'D_tie': round(dt, 6), 'se_D': round(float(sed), 4), 'z': round(float(D / sed), 2),
                      'category': cat, 'flips_without_wins': bool(dr + dt < 0)})
    def summ(ps):
        c = Counter(p['category'] for p in ps); m = len(ps)
        rating_share = (c['rating decided'] + c['both, rating led']) / m
        return {'pairs': m, 'categories': dict(c), 'rating_decided_or_led_share': round(rating_share, 3),
                'wins_decided_or_led_share': round((c['wins decided'] + c['both, wins led']) / m, 3),
                'within_1_96_se_share': round(float(np.mean([abs(p['z']) < 1.96 for p in ps])), 3),
                'within_1_se_share': round(float(np.mean([abs(p['z']) < 1 for p in ps])), 3),
                'median_abs_z': round(float(np.median([abs(p['z']) for p in ps])), 2),
                'flips_without_wins': sum(p['flips_without_wins'] for p in ps)}
    allp, top = summ(pairs), summ(pairs[:25])
    h1, h2 = allp['rating_decided_or_led_share'] > .5, allp['within_1_96_se_share'] > .5
    verdict = 'supported' if h1 and h2 else 'contradicted' if not h1 and not h2 else 'mixed'
    doc = {'question': 'Q-026', 'source': 'data/season-2026-report.json', 'report_generated_at': d['generated_at'],
           'data_changed_at': d['data_changed_at'], 'teams': len(rk),
           'ranks_follow_score': all(a['rank_score'] >= b['rank_score'] for a, b in zip(rk, rk[1:])),
           'uncertainty_model': {'games_used': len(res), 'residual_sd_points': round(s, 2), 'home_field': hfa,
                                 'rating_contribution_per_rating_point': round(k, 5),
                                 'median_games_per_team': float(np.median(list(n.values())))},
           'all_pairs': allp, 'top_25_pairs': top, 'H_rating_decides_more': h1, 'H_majority_within_uncertainty': h2,
           'preregistered_verdict': verdict, 'pairs': pairs}
    (HERE / 'adjacent_pairs.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


if __name__ == '__main__':
    d = main(); print(json.dumps({k: v for k, v in d.items() if k != 'pairs'}, indent=1))
    for p in d['pairs'][:25]: print(p['rank'], p['higher'], '>', p['lower'], p['category'], 'D', p['D'], 'z', p['z'])
