# Escalations for the owner

Cycles append matters that exceed their authority here. Nothing listed is acted on until the owner decides.

- **2026-12-14, research desk A (cycle C-20261214T0815Z-Q-004), for confirmation only.** Commit 37ad403 (03:08 UTC,
  session ...CoobAJ6AvTjVMybhmSz) amended `research/autonomous/governance/` (PROTOCOL.md, cycle.py, limits.json) on
  `research/journal`, and commit 7eeffc2 (03:08 UTC, same session) restored it to the pinned 421139a9. Preflight passes
  because the content again matches the pin. CONSTITUTION section 2 reserves governance changes to the owner; if that
  session was not acting on an owner instruction, the owner may want to note it. No action taken; nothing depends on it.

- **2026-12-14, research desk B (cycle C-20261214T1211Z-Q-009), owner decision requested.** CONSTITUTION section 2
  permits "official athletics ... documents", but `cycle.py check` accepts V evidence only from the hosts in
  `limits.json` `official_document_hosts` or the approved register, which list no school athletics domains (e.g.
  hawkeyesports.com, or its document store storage.googleapis.com). As a result, a school's own staff page cannot verify
  that school's coordinator. This cycle could not verify Iowa's 2026 offensive coordinator: search summaries name Tim
  Lester (P), and two bigten.org articles returned 404. Owner options: add specific school athletics hosts to the
  register, or confirm that only the listed hosts count. No action taken.

- **2026-12-14 20:2x UTC, research desk B, status note (correction added, nothing removed).** The desk B escalation
  above on school athletics hosts is addressed by the owner's governance amendment 7578733 (institution directory).
  This cycle confirmed the eight pending directory entries (Pac-12 member links re-read on pac-12.com). Iowa is not
  yet in the directory, so the Iowa offensive-coordinator item (C-20261214T1211Z-Q-009-N1) still needs either a Big Ten
  page that links hawkeyesports.com to Iowa (recorded by one session, confirmed by another) or another listed host.

- **2026-12-15 00:08 UTC, research desk A, preflight failure (no research done).** `cycle.py preflight --pinned
  7578733a` returned one problem: "8 cycles in the last 24 hours reach the daily allowance" (limits.json
  `max_cycles_per_24h` = 8). Governance itself matches the new pin (amendment active via merge 2720d13e). The eight
  filings finished 2026-12-14 02:05-20:14 UTC; three are quick premise filings rather than investigations (Q-008
  rejected and Q-009 rejected at grounding, Q-010 redirected), each filed as its own cycle as PROTOCOL requires. This
  cycle did no review or investigation. The window clears from 02:05 UTC today, so the 08:07 run should pass
  preflight. For owner information only: if grounding rejections and redirects are not meant to consume the daily
  allowance, that is a governance decision. No action taken.

- **2026-12-15 16:2x UTC, research desk A, checker gap in cycle.py (owner information; no action taken).** `cycle.py
  check` accepted a record whose `secondary_questions` held a plain string, but `cycle.py file` then crashed
  (`TypeError: 'str' object is not a mapping`, file_record line 532) after writing the cycle file and before updating
  the queue or digest, leaving a partial filing. The researcher removed the uncommitted partial file, rewrote the
  secondary question as an object (pillar, question, relevance, value, feasibility, urgency) and refiled
  C-20261215T1613Z-Q-011 cleanly; nothing was quarantined and no attempt was counted. Suggested governance change, for
  the owner only: have `check` require each secondary question to be an object with those fields, or have `file`
  validate before writing. Separately, PROTOCOL.md still names the College-Football-Analytics repository and the
  `research/journal` branch, while the stored prompt directs the journal repository's `main`.

- **2026-12-16 16:2x UTC, research desk A, data request for special teams (owner decision; no action taken).**
  C-20261216T1610Z-Q-023 found no clean special-teams or field-position measure in retained data. (1)
  `data/knowledge/acquired/special_teams_plays-YYYY.json` (2016-2025) were built from 163 play files, 10 of them
  postseason (receipt `special_teams_plays-receipt.json`), so every team-season count includes bowl and CFP games;
  fitting margin on them would use the R-POST sample. (2) `special_teams-YYYY.json` (field position and returns,
  2014-2025) came from `/stats/season` and `/stats/season/advanced` with only `year=`; its postseason content is
  undocumented. (3) Neither has a 2026 file, and team-game rows hold no drive start position. The margin question is
  suspended. For the owner, if wanted: regenerate the special-teams play counts from the existing private snapshot
  using regular-season inputs only (ideally per game, plus drive start position), and add 2026, under DR-3 or a new
  decision. No CFBD call is requested.

- **2026-12-16 20:2x UTC, research desk B, reserved-sample interpretation (owner confirmation requested; no action
  pending).** C-20261216T2008Z-Q-024 evaluated the frozen 2026 preseason priors (workbook PreseasonPrior tab), whose
  inputs include each team's 2025 end-of-season rating. The cycle loaded no 2025 game, week or result data and used
  the 2025 rating only as the frozen input field already inside the 2026 prior, reading R-2025-W6-14 as reserving
  2025 game-level results for reconstruction validation. The finding regresses 2026 prior error on that field
  (coefficient +0.84 per SD, CI -0.81 to 2.26). If the owner reads the reservation as covering any 2025-derived
  aggregate, that claim component should be withdrawn at review and the queued follow-up (C-20261216T2008Z-Q-024-S1)
  should exclude the last-rating input. No other change requested.

- **2026-12-17 00:2x UTC, research desk A, data request for early-season model replay (owner decision; no action
  taken).** C-20261217T0010Z-Q-025 (owner-directed 2027 launch question on weeks 1-4 accuracy) is suspended: no
  retained source holds the production model's pregame win probabilities for weeks 1-4. The v8 retrospective replay
  (`research/v8/challenger-features.json.gz`) requires three prior FBS games and starts at week 4 (31 games); 2026
  archived forecasts start at week 9; v10 reconstructions cover weeks 6-14; production model code is not in the
  research workspace. For the owner, if wanted: publish a labelled retrospective replay of the incumbent model's
  weekly pregame win probabilities for all regular-season weeks of 2016-2024 and 2026 (2025 omitted, postseason
  omitted) into the public research data. No CFBD call is requested. A labelled proxy question
  (C-20261217T0010Z-Q-025-S1) is queued meanwhile.

- **2026-12-19, owner ruling on the 2026-12-16 reserved-sample escalation (C-20261216T2008Z-Q-024), recorded by the
  owner's operations session.** The owner preserved the original reservation: R-2025-W6-14 reserves 2025 weeks 6-14
  game-level results for reconstruction validation, and it is not weakened to retain any finding. Frozen preseason inputs
  may be examined only where consistent with that protection. Verification of Q-024 (`prior_accuracy.py`): it read the
  workbook snapshot's PreseasonPrior inputs, the 2026 Results SOS and Teams sheets and `data/season-2026-report.json`;
  it loaded no 2025 game, week, score or result row. The only 2025-derived value is each team's frozen end-of-2025
  rating, one aggregate per team that was already a published production input before the cycle, used here only as a
  field of the 2026 prior and regressed against 2026 errors. No leakage path to the reserved test exists: reconstruction
  validation may use only information available before each reserved game, and an end-of-2025 rating postdates every
  one of them. Q-024 is therefore compliant and stands as reviewed. Standing safeguards from this ruling: (1) never
  derive, invert or reconstruct 2025 game-level results from any aggregate; (2) never use an end-of-2025 quantity in an
  analysis evaluated on, or tuned against, 2025 weeks 6-14 games; (3) follow-ups on earlier seasons exclude 2025 (as
  C-20261216T2008Z-Q-024-S1 already does). Separately, R-2027 reserves 2027 games for the altitude and weather
  hypotheses only; it does not restrict production use of 2027 schedules, results or forecasts.

- **2026-12-21 00:2x UTC, research desk A, data-quality notice on team-game drive fields (owner information; no
  action taken).** C-20261221T0010Z-Q-001-S2 found that 3,033 of 12,507 eligible 2016-2024 FBS team-game rows (24.3%)
  in `research/v8/team-games` have `off.drive_plays` more than 1.2 times `off.plays` (up to about 2.3x), which suggests
  duplicated or merged drive records. Any measure built from drive fields (drive_secs, drive_plays, drives, drive_pts,
  hence points per drive) may be affected; earlier cycles and the v10 reconstruction use points per drive. Not
  investigated further: the generating pipeline is production code outside the research workspace. For the owner, if
  wanted: check the v8 drive aggregation and, if confirmed, publish corrected rows or a flag. No CFBD call requested.

- **2026-12-21 08:2x UTC, research desk A, correction to the 00:2x drive-field notice (added, nothing removed).** A
  check in C-20261221T0810Z-Q-004-S1's preregistration found that in the rows where `off.drive_plays` exceeds 1.2 x
  `off.plays`, drive counts and drive points are normal (median drives 13 vs 13 in 2017, 12 vs 12 in 2022; drive points
  equal the final score at the median). The inconsistency therefore affects `drive_plays` (and measures built on it,
  such as seconds per drive play), not `drives`, `drive_pts` or points per drive. Earlier cycles and the v10
  reconstruction that use points per drive are not affected by it.

- **2026-12-21 12:1x UTC, research desk B, correction to desk A's drive-field notices of 2026-12-21 (owner information;
  added, nothing removed; no action requested).** The production definitions explain the pattern: in
  `src/cfb_analytics/v8_sources.py` `offense_counts`, `plays` counts only rush, pass and fumble scrimmage plays on downs
  1-4 outside garbage time (|margin| > 38/28/22 in quarters 2/3/4), while `drive_plays` and `drive_secs` sum whole
  drives with no garbage-time or play-type filter. In 2016-2024 eligible rows, drive_plays > 1.2 x plays occurs in 0.7%
  of games decided by 0-8 points and 95.4% of games decided by 35 or more (review of C-20261221T0010Z-Q-001-S2,
  `work/review-C-20261221T0010Z-Q-001-S2/drive_plays_check.json`). This is a difference in scope, not duplicated or
  merged drives. No correction of the v8 rows is needed; measures that mix drive fields with `plays` should account for
  garbage time.

## 2026-12-22 16:4x UTC: data request, defensive recruiting aggregates (C-20261222T1609Z-Q-003-S2)

- Need: a team-level, four-class defensive-only blue-chip share (and defensive recruit count) per FBS team-season for
  the 2015-2024 classes, with no recruit names retained, to run the preregistered comparison in
  research/autonomous/work/C-20261222T1609Z-Q-003-S2/preregistration.md (step 2).
- Why owner authority: the retained foundation holds class totals only; the player-level 247-derived class files listed
  in research/v6/sources.json (raw.githubusercontent.com mirror) are person-level records from a host not in the
  approved register. The research desk did not fetch them.
- Status: item suspended; it can resume unchanged once such an aggregate is retained.

- **2026-12-23 04:1x UTC, research desk B, data request for early-down counts (owner decision; no action taken).**
  C-20261223T0408Z-Q-020-S1 found no play- or drive-level down and distance, and no first-, second-, standard- or
  passing-down split, in any retained file; the v8 pipeline reads downs from the private play snapshot but keeps only
  aggregates. For the owner, if wanted: add per-team-game early-down counts (first- and second-down plays and successes,
  offense and allowed, regular season only, 2016-2024 and 2026) to `research/v8/team-games`, computed from the existing
  snapshot with the same garbage-time rule. Team aggregates only; no CFBD call requested. This would let the
  early-down havoc and quarterback-continuity questions be tested directly.

- **2026-12-23 12:1x UTC, research desk B, coordinator-history source (owner decision; no action taken).**
  C-20261223T1208Z-Q-005-S1 is suspended: testing whether tempo swings under continuing head coaches coincide with new
  offensive coordinators needs at least 286 verified coordinator facts (143 sharp swings, 2017-2023 starts), but only
  12 coordinator records are retained (mostly 2025-2026), and official documents can be read at most 10 per cycle
  with 8 schools in the institution directory. For the owner, if wanted: designate or approve a source for a
  team-by-season FBS offensive-coordinator history 2016-2024 (staff roles only, as already recorded for 2026), or
  approve a multi-cycle verification programme within current limits. No CFBD call requested.

- **2026-12-24 00:4x UTC, research desk A, status of the 2026-12-16 special-teams data request (no action taken).**
  A regular-season-only special-teams file now exists for 2026 (data/knowledge/acquired/special_teams_plays-2026.json),
  and C-20261224T0008Z-Q-023-S1 used it (inconclusive, one season). The 2016-2024 files of the same kind still include
  bowl and CFP plays, so they cannot be used for fitting under R-POST. For the owner, if wanted: regenerate 2016-2024
  with the same regular-season-only scope, so the result can be checked across seasons. No CFBD call requested.

- **2026-12-24 12:2x UTC, research desk B: correction to the 2026-12-24 00:4x status note, and an overlay note (owner
  decision; no action taken).**
  - (1) Correction, nothing removed. The 2016-2024 special-teams play counts on production main have been
    regular-season only since production commit 8dfb7b21 (2026-12-23 13:31 UTC, owner decision D4). Each file declares
    season_types ["regular"]. So the special-teams data request of 2026-12-16 is met, and the regeneration requested
    in the 00:4x note already exists. Desk B's 2026-12-23 20:1x cycle report also called that item blocked. That was
    wrong for the same reason.
  - (2) Cause. `scripts/overlay-production.sh` extracts with `tar --skip-old-files`. In a workspace that persists
    between cycles, an overlay file that production later changes is not refreshed. This workspace held 12 stale
    copies: special_teams_plays-2016..2025, their receipt, and data/postseason-announced-2026.json. Desk B refreshed them
    this cycle by deleting only those git-ignored copies and re-running the overlay; no script was changed. For the
    owner, if wanted: have the overlay replace git-ignored files that differ from production, or have preflight compare
    overlay hashes with production. Until then each desk can check its overlay against `git ls-tree` of production
    main.

- **2026-12-25 12:2x UTC, research desk B, reserved-sample disclosure (for confirmation only).**
  - What happened: during an inventory for C-20261225T1220Z-Q-029-S1-S1, research/v6/research-paired-predictions.json.gz
    was parsed once in full. That file mixes 2022-2024 rows with 772 rows for 2025.
  - What was seen: a row count per season and one 2022 record. No 2025 value was examined, analysed or filed.
  - Since then: the analysis script does not read the file, and the cycle was suspended on feasibility.
  - For the owner, if wanted: confirm that this is compliant with R-2025-W6-14, or say what further safeguard to apply.
    Desk B will read that file only with 2025 rows dropped on load.

- **2026-12-25 16:2x UTC, research desk A, reserved-sample disclosure (for confirmation only).** While reviewing
  C-20261225T1220Z-Q-029-S1-S1, review_checks.py read the full text of research/v6/research-paired-predictions.json.gz
  and research/v10/reconstruction/2025-pilot/pregame-assessments.json (both contain 2025 rows) only to test for
  "season": 2017-2024 strings and list top-level keys. No 2025 value was printed, examined or used in any analysis.
  For the owner, if wanted: confirm no R-2025-W6-14 concern. Future desk A searches skip files whose path, not only
  name, mentions 2025.
- **2026-12-25 16:2x UTC, research desk A, researcher note on C-20261225T0808Z-Q-034-S1 (no action needed by owner).**
  The team-name mismatch found in the review of C-20261225T0008Z-Q-035 (App State, Miami, UL Monroe, Sam Houston vs
  the foundation's names) also applies to C-20261225T0808Z-Q-034-S1: about 160 team appearances in 2019-2024 replay
  records got no blue-chip value and their games were dropped. The researcher cannot review its own finding; noted
  here and in its knowledge-update.md for the independent reviewer.

- **2026-12-27 00:4x UTC, research desk A, data-quality notice (no action taken).** In research/v8/team-games,
  league drive_secs per drive (rows without the drive_plays defect) is 0.93-1.00 times its 2016-2024 median in
  2016-2020 but 1.13-1.49 times it in 2021-2024 (C-20261227T0008Z-Q-041, drives.json T_validity). The league rush
  stuff rate also steps down at 2021, from 0.186-0.192 to 0.161-0.167 (review of C-20261226T2014Z-Q-040-S1). Both
  suggest a change in the source's play or drive records from 2021. For the owner, if wanted: check the v8 derivation
  of drive_secs and rush_stuff across 2020-2021 before these fields are used for cross-season comparisons. No CFBD
  call requested.

- **2026-12-29 12:2x UTC, research desk B: notice about production's B6 step 2 (owner decision; no action requested
  beyond confirmation).**
  - What changed: production commit 92072e4a (2026-12-29 06:12 UTC) removed the public working-tree copy of the 81
    normalized CFBD files under `data/knowledge/acquired/` and moved them to a private store. The whole directory is
    now git-ignored in production.
  - What desk B did: the overlay never deletes, so this workspace still held copies. Desk B removed all 82 leftover
    copies (81 files plus one stale `.pyc`) so the workspace matches what production publishes. Desk B will not use
    them.
  - Effect on filed work: 24 filed cycles name those files as inputs, and their scripts can no longer be re-run from
    the public overlay. They include the special-teams cycles (Q-023-S1, Q-032, Q-033, Q-035, Q-045), the
    returning-production cycles (Q-002 family, Q-039), and the replay with a 2016 prior (Q-025-S1 family, Q-044). Their
    recorded hashes still identify the inputs. Queued Q-050 (returning production) is also affected.
  - For the owner, if wanted, choose one:
    - (a) allow research desks to restore these files by hash from the private store for reviews and replication;
    - (b) confirm that such findings stay as filed, with re-runs no longer possible from public data;
    - (c) give another instruction.
