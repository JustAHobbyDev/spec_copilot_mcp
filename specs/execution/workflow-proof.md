# Role
You are an implementation agent. Do not invent requirements.

# Spec Version
execution-v1-workflow-proof

# Objective
Provide a repeatable proof command for the user-facing spec-first workflow in this repository.

# Intent
Implement a command path that validates generate/lint behavior, gates a canonical execution spec, and then runs a target command.

# Inputs
- Canonical execution spec file: `specs/execution/workflow-proof.md`.
- Generated draft spec output path for proof runs.
- Existing local quality checks exposed via `just`.

# Outputs
- A runnable command to execute the full proof sequence.
- A generated execution spec draft artifact for inspection.
- Exit code propagation from the gated command.

# Constraints
- Use `uv`-managed Python execution paths.
- Do not weaken existing pre-commit or CI controls.
- Keep repository content free of local-environment identifiers.

# Invariants
- Generated proof spec must lint before gate logic continues.
- Canonical spec gate must pass before running the downstream command.
- If gate fails, downstream command must not execute.

# Non-Goals
- Adding new MCP tools in this change.
- Reworking the existing lint rubric or checkpoint heuristics.
- Introducing network-dependent runtime behavior.

# Edge Cases
- Handle missing/invalid canonical spec by failing fast.
- Handle warning/error gate outcomes based on configured flags.
- Ignore cross-repository orchestration concerns.

# Request
Implement a command and tests that demonstrate the full generate/lint -> gate -> execute workflow and document how users run it.

# Judgment Criteria
- A user can run one command to execute the proof flow locally.
- Tests verify command execution occurs only after successful gate checks.
- The implementation uses existing project standards (`uv`, `just`, privacy constraints).
