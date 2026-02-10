# spec-copilot-mcp

Local stdio MCP server for Codex that provides:

- `generate_spec`
- `lint_spec`

## Quick Start

```bash
cd <repo-root>
just sync
just test
```

## Run the MCP Server Locally

```bash
cd <repo-root>
uv run python spec_copilot_mcp.py
```

This runs a stdio MCP server (no HTTP port).

## Spec Standard

`generate_spec` now follows progressive formalization:

- `discovery`: exploration-first spec for surfacing assumptions and unknowns
- `design`: convergence spec focused on tradeoffs and validation
- `execution`: implementation-ready spec with explicit contracts and non-goals

Across all phases, the linter enforces explicit separation of:

- `Intent`
- `Constraints`
- `Judgment Criteria`

Reference guides:

- `support/specs/spec-style-guide.md`
- `support/specs/spec-linter-checklist.md`
- `support/specs/failure-taxonomy.md`
- `support/specs/postmortem-template.md`
- `support/specs/codex-spec-standard.md`

## Execution Gate

Use the spec gate to block execution commands unless the spec passes lint:

```bash
cd <repo-root>
uv run python -m spec_copilot.gate \
  --spec-file specs/execution/my-task.md \
  --phase execution \
  -- uv run python -m pytest -q
```

CI also enforces this for `specs/execution/*.md` via:

- `.github/workflows/spec-gate.yml`

## Privacy Constraint

This repository forbids leaking local-environment identifiers in committed content.

- Policy: `AGENTS.md`
- Enforcement test: `tests/test_privacy_constraints.py`

## Checkpoint Pre-Commit Gate

Install repo hooks once:

```bash
cd <repo-root>
./scripts/install-hooks.sh
```

Behavior on `git commit`:

1. Evaluate staged changes for checkpoint value.
2. If value threshold is met, auto-create and stage `checkpoints/vX.Y.md`.
3. Determine pre-commit mode (`auto` => `standard|strict`) from staged files.
4. Run just checks for the selected mode.
5. Continue commit only if checks pass.

Current trigger heuristic:

- large or moderate diff size
- core implementation or CI workflow changes
- test surface changes
- process/spec governance doc changes

If a checkpoint file is already staged, auto-creation is skipped.

### Commit Mode Rules

- Use `strict` when staged files touch executable logic or control surfaces:
  - `spec_copilot/`, `spec_copilot_mcp.py`, `tests/`, `scripts/`,
  - `.github/workflows/`, `Justfile`, `pyproject.toml`, `uv.lock`
- Use `standard` for docs/checkpoints/planning-only changes.
- Auto mode defaults to the rule above and is used by git hooks.

Run manually before commit if desired:

```bash
just precommit-check
```

Force mode:

```bash
just precommit-check-standard
just precommit-check-strict
```

## Register with Codex

```bash
cd <repo-root>
codex mcp add spec_copilot -- uv run --project "$(pwd)" python "$(pwd)/spec_copilot_mcp.py"
codex mcp list
```

Alternative config in `<codex-home>/config.toml`:

```toml
[mcp_servers.spec_copilot]
command = "uv"
args = [
  "run",
  "--project",
  "/path/to/spec_copilot_mcp",
  "python",
  "/path/to/spec_copilot_mcp/spec_copilot_mcp.py",
]
```

## Tool Contracts

### `generate_spec`

Inputs:
- `objective: str` (required)
- `phase: str` (required; `discovery|design|execution`, defaults to `execution` behavior if unknown)
- `context: str` (optional)
- `constraints: str` (optional)

Output:
- `spec_text: str`
- `version_hint: str`
- `phase: str`

### `lint_spec`

Inputs:
- `spec_text: str` (required)
- `phase: str` (optional, default `execution`)

Output:
- `ok: bool`
- `phase: str`
- `failed_checks: list[dict]`
- `error_count: int`
- `warning_count: int`

## Example Codex Prompt

Use this in a Codex run:

```text
Call spec_copilot.generate_spec for phase=execution and objective="Implement Kalshi BTC 15m loader".
Then call spec_copilot.lint_spec on the generated spec.
If lint returns any errors, revise and relint until errors are 0.
Only then implement code changes.
```

## End-To-End Workflow Proof

Run the canonical user-flow proof locally:

```bash
cd <repo-root>
just workflow-proof
```

What it does:

1. Generates an execution spec draft and lints it.
2. Runs the canonical gate against `specs/execution/workflow-proof.md`.
3. Executes `just check-strict` only if the gate passes.
