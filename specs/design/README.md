# Design Specs

Use this directory for design-phase specs after discovery and before execution.

Revision structure:

- `specs/design/<task-id>/v1.md`
- optional additional revisions as needed (`v2.md`, `v3.md`, ...)

Progression policy:

- At least 1 design revision is required before execution progression.
- Latest design revision must pass design-phase lint.
- Section interview flow handles iterative refinement inside each draft session.

Helpful commands:

```bash
just mcp-draft-phase <task-id> design
just phase-progression-gate <task-id>
```
