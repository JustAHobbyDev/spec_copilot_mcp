# Agent Constraints

## Privacy And Portability

- Never include local environment identifiers in repository content.
- Forbidden in docs, specs, checkpoints, and examples:
  - absolute user-specific paths in local home directories
  - machine-specific home shortcuts tied to local tooling
  - real local usernames or workstation-identifying strings
- Use placeholders instead:
  - `<repo-root>`
  - `<codex-home>`
  - `<user-home>`

## Enforcement

- Treat any detected local-environment identifier as a blocking issue.
- Fix the source content before proceeding with other changes.

## Task Runner

- Use `just` as the primary task runner for local workflows.
- Before committing, run `just precommit-check` (or a stricter mode when needed).
- If `Justfile` is staged, treat it as strict pre-commit scope and include checkpoint handling.

## Python Toolchain Standard

- Use `uv` as the required Python package and environment manager for this repository.
- Run Python entry points with `uv run ...` rather than invoking `python` directly.
- Manage dependencies with `uv` commands (`uv sync`, `uv add`, `uv remove`), not `pip` or ad-hoc virtualenv workflows.
- When adding docs, scripts, or automation commands, prefer `uv`-based examples and execution paths.

## Repository Scope

- This repository's primary purpose is MCP-based spec generation, linting, gating, and workflow tooling for other projects.
- Do not implement target product/application code in this repository by default.
- Allowed default changes: `spec_copilot/`, `specs/`, `support/`, `tests/`, `scripts/`, docs, CI, and related tooling artifacts.
- Treat new staged files under `implementations/` as out-of-scope and block commits unless explicitly overridden for temporary sandbox work.

## MCP Contract Stability

- For `v1.0.x`, treat MCP tool request/response schemas as additive-only.
- Do not rename or remove existing MCP fields in `v1.0.x`.
- Any behavior requiring schema contraction or incompatible shape changes must be deferred to a planned minor/major contract version.
