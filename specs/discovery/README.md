# Discovery Specs

Use this directory for discovery-phase specs before design/execution.

Revision structure:

- `specs/discovery/<task-id>/v1.md`
- optional additional revisions as needed (`v2.md`, `v3.md`, ...)

Progression policy:

- At least 1 discovery revision is required before execution progression.
- Latest discovery revision must pass discovery-phase lint.
- Section interview flow handles iterative refinement inside each draft session.

Helpful commands:

```bash
just mcp-draft-phase <task-id> discovery
just phase-progression-gate <task-id>
```
