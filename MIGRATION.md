# Migration from the production repository (2026-12-15)

The research history was moved here from the `research/journal` branch of
`landrumc16/College-Football-Analytics` with `git filter-repo --preserve-commit-hashes --paths-from-file`, keeping
only research-owned paths:

- `research/autonomous/` (journal, governance, cycles, reviews, work, escalations)
- `tests/test_autonomous_research.py`
- the research inputs the journal added: `research/v10/identity/` study files, `research/v10/SAMPLE-LEDGER.md` and
  three notes in `docs/knowledge/matchup/`

Production code, workflows, the prediction engine, application files and production data were not copied. The research
reads production data at run time from the public production repository (`scripts/overlay-production.sh`).

## What was verified before transfer

- The content of every kept path at the new head is byte-identical to `research/journal` at `7e14ee92`; the
  `research/autonomous` tree is the same object (`d6a7d9d1`), and so is the governance tree (`e956bb04`).
- No credentials, private keys, email addresses or phone numbers in any commit; no copies of pages or documents
  (`.pdf`, `.html`, `.doc`); excluded hosts appear only in the governance exclusion list.
- All 8 filed cycles pass the governance checker; the acceptance suite passes (19 of 19); the production publisher
  produces the same 3 findings, 2 held, 0 withdrawn.

## Commit hashes

Commit messages are unchanged, so they still cite the original hashes (for example, a preregistration "pushed in
bba24fb before analysis"). `commit-map.tsv` maps each original commit to its commit here, including the 7 journal commits migrated at cutover
(2026-12-15, journal head `d3bba6f9`, same deterministic filter; the earlier head here was an ancestor). The originals remain
verifiable in the frozen `research/journal` branch of the production repository.
