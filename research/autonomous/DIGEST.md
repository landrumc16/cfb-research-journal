# Autonomous research digest

Generated 2026-12-16 08:12 UTC by research/autonomous/governance/cycle.py. Researcher findings are not independent knowledge until another session reviews them.

## Findings

| Cycle | Pillar | Question | Verdict | Status |
|---|---|---|---|---|
| C-20261216T0408Z-Q-013 | schemes | Do pass-heavy offenses (early-down dropback share) lose more of their usual efficiency against high-sack-rate  | contradicted | reviewed_with_qualifications |
| C-20261216T0010Z-Q-012 | matchups | Which matters more for who wins a game: the success-rate gap or the explosive-play-rate gap between the two te | supported | researcher_finding |
| C-20261215T2010Z-Q-018 | accountability | For completed 2026 regular-season games with authentic archived pregame forecasts, which unit-level gaps (rush | mixed | reviewed_with_qualifications |
| C-20261215T1613Z-Q-011 | matchups | Do season-to-date unit edges (rushing offense success rate against the opponent's run-defense success rate all | inconclusive | independently_reviewed |
| C-20261215T1212Z-Q-001-S1 | teams | Does a shrinkage estimate of run-share identity (close-game share pulled toward full-season share by close-gam | inconclusive | reviewed_with_qualifications |
| C-20261215T0810Z-Q-009-N1 | coaching | Who is Iowa's 2026 offensive coordinator, verified in an official document on a listed host (Iowa or opponent  | supported | independently_reviewed |
| C-20261215T0412Z-Q-007 | teams | Was Iowa's 2026 fall in close-game run share a choice, or forced by game state and opponents? | supported | reviewed_with_qualifications |
| C-20261214T2013Z-Q-005 | schemes | After a coaching change moves tempo sharply in year 1, does the new tempo persist in year 2, or partly revert? | mixed | reviewed_with_qualifications |
| C-20261214T1610Z-Q-003 | personnel | Why does defensive run quality barely change when the head coach changes: is it more closely tied to returning | supported | reviewed_with_qualifications |
| C-20261214T1609Z-Q-010 | economics | Which European soccer clubs had the highest wage bills in 2025? | redirected | researcher_finding |
| C-20261214T1211Z-Q-009 | schemes | What are the play-calling tendencies of Iowa's 2026 offensive coordinator Marcus Delaney on third down? | rejected | independently_reviewed |
| C-20261214T0815Z-Q-004 | coaching | Do the lasting-cohort tenure gains exceed what selection on early noise alone would produce (a survivorship si | supported | independently_reviewed |
| C-20261214T0812Z-Q-008 | history | How did Texas Tech's 31-28 regular-season win over Alabama in 2019 shape its later passing identity? | rejected | independently_reviewed |
| C-20261214T0414Z-Q-002 | coaching | Is the year-1 offensive decline after a head-coach change explained by lower returning production rather than  | contradicted | independently_reviewed |
| C-20261214T0202Z-Q-001 | teams | Is a team's close-game run-share preference stable from one season to the next when the head coach is unchange | mixed | reviewed_with_qualifications |

## Summaries

- **C-20261216T0408Z-Q-013** (contradicted, reviewed_with_qualifications): No sign that pass-heavy offenses suffer more than run-heavy offenses against defenses that get lots of sacks, once each team's usual efficiency is accounted for. In 9,414 offense-games from 2016-2024 and 2026, the extra loss was +0.4 percentage points of success rate (CI -0.5 to +1.3), in the opposite direction to the hypothesis, and an extra loss of 1.5 points or more is ruled out. Dropback success (-0.2 pp, CI -1.4 to +1.1) and sacks per dropback (-0.35 pp) told the same story. The answer could differ for early-down passing tendency, which the data cannot measure, and the two eras disagree in sign (+1.6 pp in 2016-2020, -0.6 pp after), so the main result is an absence of a large effect, not proof of none.
- **C-20261216T0010Z-Q-012** (supported, researcher_finding): The in-game success-rate gap mattered more than the explosive-play gap for who won: its unique contribution was about four times larger (log-loss 0.118 vs 0.031), larger in every resample and every season; the team with the higher success rate won 76% of games, the more explosive team 71%. Underdog wins leaned more on explosiveness: 18.9% of underdog wins came with the explosive edge but not the success edge, against 11.2% of favorite wins (difference 7.7 pp, CI 5.3 to 10.0). Part of that reflects underdog wins being narrower: within final-margin bands the difference falls to 5.0 pp, still positive in each band. These are in-game associations, not causes.
- **C-20261215T2010Z-Q-018** (mixed, reviewed_with_qualifications): In 259 FBS regular-season games from weeks 10-14 of 2026 with forecasts archived before kickoff, the forecast missed the final margin by 12.0 points on average and picked the wrong winner 32% of the time. Unanticipated turnover margin and dropback (passing) success gaps together account for most of the explained miss: unique R^2 0.16 and 0.15, against 0.07 for rushing success and 0.03 for red-zone TD rate; all four together explain 59%. Neither turnovers nor passing clearly leads (turnovers rank first in 61% of resamples, passing in 39%), so the preregistered rule gives mixed. In the 26 largest misses, turnovers were the top unit in 12 and passing in 9, about the same mix as in all games, so big misses look like larger versions of ordinary ones. Field position could not be measured. These are post-game accounting relationships, not causes.
- **C-20261215T1613Z-Q-011** (inconclusive, independently_reviewed): Under the preregistered rule the result is inconclusive. Adding season-to-date rushing and dropback success edges to a points-per-game baseline lowered out-of-sample error by 0.12 points (RMSE 16.47 to 16.35, CI 0.04 to 0.20): a real but small gain, under the preregistered 0.15-point bar. A single unit-blind success-rate edge gave almost the same gain (0.11), and splitting it into rushing and passing units added 0.015 (CI -0.019 to 0.048). Unit edges help mainly as a better strength measure; this test finds no evidence that the run/pass composition of a matchup adds predictive information beyond overall efficiency. Nothing here is causal.
- **C-20261215T1212Z-Q-001-S1** (inconclusive, reviewed_with_qualifications): Close-game run share adds almost nothing to full-season run share as an identity measure. Under the preregistered estimate, the team-specific gap between close-game and full-season share was no larger than noise, so the shrinkage estimate put under 1% weight on close games and predicted exactly as well as the full-season share (r 0.701 vs 0.701; close-game share alone 0.663). The preregistered noise term was too large because close games are part of the full season. Corrected post hoc, a small real gap remains (SD about 1.7 pp) and the shrinkage weight on close games is 9-18% at 3-7 close games, but prediction still improves by only +0.001 in r (CI -0.002 to +0.005). The preregistered rule gives inconclusive; the practical reading is to use full-season run share, lightly adjusted at most.
- **C-20261215T0810Z-Q-009-N1** (supported, independently_reviewed): Tim Lester is Iowa's offensive coordinator in the 2026 season. The University of Minnesota's official game notes for the Oct. 24, 2026 Minnesota-Iowa game (Minnesota won 13-10, catalog-confirmed) refer to "Iowa offensive coordinator Tim Lester" and say he was Western Michigan's head coach in 2020-21, having taken over there in 2017. "Delaney" appears nowhere in the 650 KB of extracted text. This positively confirms that the Q-009 premise (Marcus Delaney as Iowa's coordinator) was false. How many seasons Lester has held the role was not stated in the document and remains unverified.
- **C-20261215T0412Z-Q-007** (supported, reviewed_with_qualifications): Iowa's 2026 drop in run share was not forced by game state or opponents. In 2026 Iowa's margins and opponents would have predicted slightly more running than in 2024 (+2.4 pp), yet Iowa ran 10.0 pp less over its 11 regular-season FBS games (62.0% to 52.0%). Beyond the league-wide expectation, Iowa went from +10.8 pp (8th most run-heavy of 134) to -1.6 pp (78th of 138), a change of -12.4 pp (CI -19.3 to -5.8). The same drop appears in close games (-16.0, 3 games each, descriptive) and in games Iowa led by more than 8 (-12.8). 'Choice' here means not explained by final margin or opponent defence; whether it came from a new offensive coordinator, the quarterback or another cause is not identified.
- **C-20261214T2013Z-Q-005** (mixed, reviewed_with_qualifications): Sharp first-year tempo changes under a new head coach mostly last into year 2, but no more than equally sharp tempo swings under a continuing coach. The preregistered coefficient puts the retained share at about half (0.50, CI 0.31-0.67), so the rule gives mixed. That coefficient splits the reversion with the prior-level term (they correlate -0.86); taken together, the model implies about 76% of a new staff's year-1 move remains in year 2 (CI 63-87%, post-hoc), against 70% (61-80%) for same-coach swings. The new-coach advantage (+0.06, CI -0.16 to +0.28) is not distinguishable from zero. 88% of new staffs' sharp moves keep the same direction in year 2.
- **C-20261214T1610Z-Q-003** (supported, reviewed_with_qualifications): Run defense keeps its rank through a head-coach change as well as it does without one (lag-1 r 0.40 after a change vs 0.37 under continuity; difference -0.03, CI -0.17 to +0.09), while tempo (0.17 vs 0.63) and pass defense (0.28 vs 0.47) lose persistence, so the method can detect staff effects. Four-class blue-chip share explains about three times as much next-season run-defense variance as the change indicator (dR2 0.045 vs 0.015; +0.34 percentile per blue-chip point, CI 0.25-0.43); whole-roster retention adds nothing. Preregistered verdict: supported. One qualification: a change still lowers the year-1 run-defense level by about 8 percentile points (CI -12.4 to -3.4) after talent is controlled, so a new staff is a one-time level cost, not a reshuffle of who is good. Run-defense rank is also noisy in general (r about 0.37), which is why its absolute year-to-year movement looks the same with or without a change. Returning defensive production could not be tested [U].
- **C-20261214T1609Z-Q-010** (redirected, researcher_finding): Redirected: European soccer wage bills serve no institutional pillar. An admissible football question would be: "Do FBS programs' reported athletics or football expenses (official NCAA or institutional financial reports) predict their adjusted on-field strength beyond recruiting talent, 2016-2024?" (pillar: teams or competition). That version would need official financial documents, which are permitted sources, and is left for the owner or a later cycle to queue.
- **C-20261214T1211Z-Q-009** (rejected, independently_reviewed): Rejected at grounding: 'Marcus Delaney' is not in the master catalog as Iowa's 2026 offensive coordinator or in any role, and no document read this cycle confirms him. Search summaries (unopened, P) consistently name Tim Lester as Iowa's offensive coordinator for 2026, in his third season since 2024, and none mention Delaney. Two official bigten.org articles that would have verified the role returned 404, so Iowa's actual 2026 coordinator remains unverified here. Third-down tendencies were not investigated.
- **C-20261214T0815Z-Q-004** (supported, independently_reviewed): The lasting-cohort offensive gains are partly real and partly selection. Lasting tenures (54 of 96 starts, 2017-2021) reach +14.5 percentile points of points-per-drive excess in year 4; ordinary program trajectories weighted by the same survival selection reach only +4.3, leaving a gain of +10.2 (team-clustered CI 2.9 to 17.3), so selection explains about 30% (preregistered verdict: supported). Passing (+10.9) and rushing (+8.4) gains also exceed selection by year 4. In years 2-3, though, about 60% of the cohort's excess is what selection alone produces and the gains are not separable from it. A post-hoc check finds the cohort definition also selects on year 4 itself (coaches changed during year 4 are excluded): counting them lowers the ppd gain to +7.9 (CI 0.6 to 14.8) and rushing becomes indistinguishable from zero. Of the year-4 ppd excess under the published cohort definition (+14.5 here), about 30% (primary) to 45% (post-hoc, +7.9 remaining) is not a staff effect.

## Research allocation

accountability: 1, coaching: 3, economics: 1, history: 1, matchups: 2, personnel: 1, schemes: 3, teams: 3

## Corrections and quarantine

- none

## Unresolved questions

- Whether year-3 tempo holds the year-2 level for new staffs is [U] (needs year 3 <= 2024; untested).
- How much of the continuing-coach swings are coordinator changes is [U].
- The cause of Iowa's shift (offensive coordinator, quarterback, line personnel) is [U]; Iowa's 2026 offensive coordinator remains unverified at V level.
- Whether the shift persists in Iowa's 2026 CFP game is for evaluation only (R-POST), after the game.
- Iowa is not in the institution directory: bigten.org returned an advertising interstitial on every route tried (3 requests), so no official conference page linking hawkeyesports.com to Iowa was read.
- Lester's start year as Iowa coordinator (reported 2024 at P level) is not verified.
- Whether game-state-adjusted all-game run share (as in Q-007) predicts next-season close-game share better than raw full-season share is [U].
- Whether an opponent-adjusted unit edge, or a large-mismatch threshold, adds beyond overall efficiency is untested.
- Whether the validation-season variation in T1 (0.07 to 0.22) reflects a real change or noise is not assessed.
- Share of forecast misses due to field position and special teams [U].
- Whether the turnover component of misses is forecastable pregame or behaves as noise [U].
- Whether the underdog explosive route is mainly passing or rushing explosives is untested.
- How much of underdog wins with neither edge is turnovers or special teams is unmeasured here.
- Early-down dropback share interaction [U].
- Whether the era difference (2016-2020 vs later) is real or noise [U].

## Queue (top 8)

- Q-020 [matchups, open]: Is there an interaction beyond additive efficiency when a havoc-generating defense (high sack and run-stuff rates) meets
- Q-017 [personnel, open]: Do programs whose recruited-talent rank exceeds their on-field efficiency rank close the gap the following season, and d
- Q-023 [competition, open]: Which special-teams and field-position measures exist in retained repository data, and how much of game margin do they e
- C-20261215T2010Z-Q-018-S1 [accountability, backlog]: Is the turnover-margin surprise in 2026 forecast misses (C-20261215T2010Z-Q-018) predictable pregame from season-to-date
- Q-014 [teams, open]: Is third-down conversion rate above what a team's early-down success predicts a persistent team trait (repeatable from o
- Q-015 [teams, open]: Is red-zone touchdown rate (touchdowns per red-zone trip) stable within and across seasons for offenses and defenses, or
- Q-021 [schemes, open]: When a fast-tempo offense meets a slow-tempo opponent, whose pace governs the game's play count, and does the pace misma
- Q-016 [coaching, open]: Is a team's late-game success-rate change relative to its earlier play (in-game adjustment) a stable staff trait across 

## Escalations for the owner

See ESCALATIONS.md.
