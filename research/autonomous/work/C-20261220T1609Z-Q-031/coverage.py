"""C-20261220T1609Z-Q-031: what retained data exists to evaluate the incumbent model's end-of-regular-season rankings
against later results and the final AP poll? Coverage only: counts completed postseason games and ranking snapshots;
reads no score margin for analysis and computes no accuracy. No 2025 file opened.
Run from the repository root: python3 -I research/autonomous/work/C-20261220T1609Z-Q-031/coverage.py
"""
import hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
post = json.load(open(ROOT / 'data/cfbd-2026-postseason.json')); rep = json.load(open(ROOT / 'data/season-2026-report.json'))
poll = json.load(open(ROOT / 'data/poll-2026-snapshot.json')); base = json.load(open(ROOT / 'research/v6/incumbent-baseline.json'))
games = post['games']; done = [g for g in games if g.get('completed')]
out = {'inventory_only': True,
       'postseason_2026': {'retrieved_at': post.get('retrieved_at'), 'games_listed': len(games), 'completed': len(done),
                           'completed_labels': [g.get('label') for g in done],
                           'completed_both_teams_in_ranking': sum(1 for g in done if g['home'] in {r['team'] for r in rep['rankings']} and g['away'] in {r['team'] for r in rep['rankings']})},
       'published_ranking_2026': {'generated_at': rep['generated_at'], 'data_changed_at': rep['data_changed_at'], 'teams': len(rep['rankings'])},
       'ap_poll_2026': {'week': poll['poll_weeks'].get('ap_top25'), 'retrieved_at': poll.get('retrieved_at'), 'teams': len(poll['ap_top25'])},
       'historical_incumbent_rankings_2016_2024': base.get('historical_incumbent_replay'),
       'sha256': {p: sha(p) for p in ('data/cfbd-2026-postseason.json', 'data/season-2026-report.json', 'data/poll-2026-snapshot.json', 'research/v6/incumbent-baseline.json')}}
(HERE / 'coverage.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'sha256'}, indent=1))
