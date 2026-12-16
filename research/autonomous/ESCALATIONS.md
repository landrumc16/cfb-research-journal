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
