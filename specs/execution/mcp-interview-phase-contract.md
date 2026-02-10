# Role
You are an implementation agent. Do not invent requirements.

# Spec Version
execution-v1-mcp-interview-phase-contract-2026-02-10

# Objective
Implement a first-class, interview-based MCP workflow that external projects use to generate and refine their own specs across direction, alignment, design, and execution phases.

# Intent
Define a stable MCP contract and phase model that lets a client run interactive section-by-section interviews, produce versioned specs, lint drafts, and promote phases only when phase-specific gates pass.

# Inputs
- Existing MCP server entrypoint: `spec_copilot_mcp.py`.
- Existing generation and lint primitives in `spec_copilot.core`.
- Existing revision conventions: `specs/<phase>/<task-id>/vN.md`.
- Optional consumer profile file path: `spec-copilot.project.toml`.
- User-provided objective, context, constraints, and phase intent.

# Outputs
- New MCP tools and contracts:
- `start_interview`
- `answer_interview`
- `get_draft`
- `lint_draft`
- `promote_phase`
- `abort_interview`
- Persisted session artifacts under `specs/_sessions/<session-id>.json`.
- Persisted phase revisions under `specs/<phase>/<task-id>/vN.md`.
- Contract versioning in every tool response with `schema_version`.

# Constraints
- Preserve backward compatibility for existing `phase` callers.
- Add canonical phase mapping: `direction:discovery`, `direction:alignment`, `design:design`, `execution:execution`.
- Reject unknown `layer`/`mode` combinations with explicit MCP tool errors; do not silently coerce to `execution`.
- Restrict write paths to configured `project_root` under `specs/` only.
- Do not implement product features for consumer projects in this repository.
- Keep all Python commands and docs aligned with `uv` + `just` project rules.

# Invariants
- Every response includes `schema_version`, `session_id` (when session-scoped), and normalized phase identifiers.
- Interview flow is section-driven: one active required section at a time.
- `promote_phase` is blocked unless lint has zero error-level checks for the current phase.
- Promotion sequence is strict: discovery -> alignment -> design -> execution.
- Session state is resumable and deterministic from stored session artifacts.
- Spec revisions are append-only (`vN.md`), never in-place overwritten.

# Non-Goals
- Building HTTP transports or remote hosted MCP for this milestone.
- Adding autonomous implementation agents for consumer project code.
- Introducing custom phase schemas per consumer before base contract stabilizes.
- Replacing existing `generate_spec`/`lint_spec`; new tools compose around them.

# Edge Cases
- Resume a session when server restarts and session artifact exists.
- Return actionable errors when `session_id` does not exist or is closed.
- Handle user skip/revise actions without corrupting section order.
- Prevent cross-project path traversal via `project_root` or task identifiers.
- Block promotion when required sections are empty even if format lint passes.

# Request
Implement the following MCP payload contracts exactly.

## Canonical phase normalization
```json
{
  "schema_version": "1.0",
  "accepted_inputs": {
    "phase": ["discovery", "alignment", "design", "execution"],
    "layer_mode": [
      {"layer": "direction", "mode": "discovery", "normalized_phase": "discovery"},
      {"layer": "direction", "mode": "alignment", "normalized_phase": "alignment"},
      {"layer": "design", "mode": "design", "normalized_phase": "design"},
      {"layer": "execution", "mode": "execution", "normalized_phase": "execution"}
    ]
  }
}
```

## `start_interview`
```json
{
  "request": {
    "project_root": "<absolute-or-repo-root>",
    "task_id": "static-blog-generator",
    "layer": "direction",
    "mode": "discovery",
    "objective": "Build a static site generator",
    "context": "Target CommonMark and strict markdown profile.",
    "constraints": "Go latest stable, secure-by-default.",
    "profile_path": "spec-copilot.project.toml"
  },
  "response": {
    "schema_version": "1.0",
    "session_id": "<uuid>",
    "task_id": "static-blog-generator",
    "normalized_phase": "discovery",
    "required_sections": ["Role", "Intent", "Context", "Constraints", "Output Request", "Judgment Criteria", "Assumptions", "Open Questions", "Risks"],
    "active_section": "Role",
    "question": "Provide or confirm content for section: Role",
    "draft_spec_text": "<current draft markdown>",
    "status": "in_progress"
  }
}
```

## `answer_interview`
```json
{
  "request": {
    "session_id": "<uuid>",
    "action": "answer",
    "section": "Role",
    "answer": "You are a discovery facilitator focused on falsifiable assumptions."
  },
  "response": {
    "schema_version": "1.0",
    "session_id": "<uuid>",
    "normalized_phase": "discovery",
    "active_section": "Intent",
    "question": "Provide or confirm content for section: Intent",
    "draft_spec_text": "<updated markdown>",
    "remaining_sections": ["Intent", "Context", "Constraints", "Output Request", "Judgment Criteria", "Assumptions", "Open Questions", "Risks"],
    "status": "in_progress"
  }
}
```

## `get_draft`
```json
{
  "request": {"session_id": "<uuid>"},
  "response": {
    "schema_version": "1.0",
    "session_id": "<uuid>",
    "normalized_phase": "discovery",
    "draft_spec_text": "<current markdown>",
    "status": "in_progress"
  }
}
```

## `lint_draft`
```json
{
  "request": {"session_id": "<uuid>", "fail_on_warning": false},
  "response": {
    "schema_version": "1.0",
    "session_id": "<uuid>",
    "ok": true,
    "phase": "discovery",
    "error_count": 0,
    "warning_count": 0,
    "failed_checks": [],
    "blocking_sections": []
  }
}
```

## `promote_phase`
```json
{
  "request": {
    "session_id": "<uuid>",
    "target_phase": "alignment",
    "save_revision": true,
    "promotion_note": "Discovery exit criteria satisfied."
  },
  "response": {
    "schema_version": "1.0",
    "session_id": "<uuid>",
    "from_phase": "discovery",
    "to_phase": "alignment",
    "saved_revision_path": "specs/discovery/static-blog-generator/v1.md",
    "next_required_sections": ["Role", "Intent", "Current Decisions", "Open Questions", "Constraints", "Candidate Designs", "Validation Plan", "Judgment Criteria"],
    "status": "in_progress"
  }
}
```

## `abort_interview`
```json
{
  "request": {"session_id": "<uuid>", "reason": "user_cancelled"},
  "response": {
    "schema_version": "1.0",
    "session_id": "<uuid>",
    "status": "aborted",
    "saved_session_path": "specs/_sessions/<uuid>.json"
  }
}
```

# Judgment Criteria
- A consuming project can complete discovery -> alignment -> design -> execution using only MCP interview tools.
- Payload contracts are explicit enough to generate client bindings without guesswork.
- Unknown phase inputs fail loudly with actionable errors.
- Promotion and persistence behavior is deterministic and test-covered over stdio MCP integration.
