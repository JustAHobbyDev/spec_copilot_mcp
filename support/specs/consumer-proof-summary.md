# Consumer Workflow Proof Summary

## Purpose

Document the verified end-to-end behavior of the interview-driven MCP workflow when used from an external consumer project root.

## What Was Proved

A consumer project can use the local stdio MCP server to:

1. Start an interview session in `direction:discovery` mode.
2. Iteratively answer required sections.
3. Lint draft content.
4. Promote phases with strict ordering.
5. Persist session and revision artifacts inside the consumer project.

Verified phase transitions:

- `discovery -> alignment`
- `alignment -> design`
- `design -> execution`

## Proof Context

- MCP server source project: `<repo-root>`
- Consumer root used in proof run: external temporary directory
- Transport: stdio via `uv run --project <server-project> python <server-entrypoint>`

## Expected Consumer Artifacts

For `task_id=static-blog-generator`, successful proof yields:

1. `specs/_sessions/<session-id>.json`
2. `specs/discovery/static-blog-generator/v1.md`
3. `specs/alignment/static-blog-generator/v1.md`
4. `specs/design/static-blog-generator/v1.md`

## Success Criteria

A proof run is successful when all conditions hold:

1. MCP tool list includes all interview tools:
   - `start_interview`
   - `answer_interview`
   - `get_draft`
   - `lint_draft`
   - `promote_phase`
   - `abort_interview`
2. `lint_draft` returns `ok=true` before each promotion.
3. `promote_phase` enforces immediate-next-phase transitions only.
4. Artifact paths above exist in the consumer project root.

## Quick Verification

Run integration tests:

```bash
cd <repo-root>
uv run python -m pytest -q tests/test_mcp_interview_tools_integration.py
```

Run full strict checks:

```bash
cd <repo-root>
just check-strict
```

## Notes and Limits

1. This proof validates MCP orchestration and persistence behavior, not consumer product implementation quality.
2. `execution` promotion readiness is phase/workflow gating; it does not auto-generate consumer code.
3. For support incidents, follow `support/incidents/runbook.md`.
