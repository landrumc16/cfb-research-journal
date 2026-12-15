# College football research journal

The permanent record of the autonomous research desks for
[College Football Analytics](https://github.com/landrumc16/College-Football-Analytics): questions, preregistrations,
cycle records, independent reviews, escalations and the owner-approved governance under `research/autonomous/`.

Production publishes from this repository only through its own gate (`research_publication.py` there). The gate
publishes nothing unless the governance tree and `.claude/settings.json` match the values the owner approved in
production's `operations/research-publication.json`. Nothing here can change production code, workflows, prediction
methodology or the approved governance reference.

## Working here

```bash
scripts/overlay-production.sh      # lay production's public data/ and research/ inputs over the workspace (read-only)
python research/autonomous/governance/cycle.py preflight --pinned <approved_governance_commit from production main>
```

Inputs laid over the workspace are never committed (see `.gitignore`). Raw restricted corpora, credentials and copies
of source documents never belong here; the governance checker refuses document copies and requires every extracted
fact to cite its URL and access date.

## History

Migrated on 2026-12-15 from the `research/journal` branch of the production repository, which stays there unchanged
as a frozen archive. See [MIGRATION.md](MIGRATION.md).
