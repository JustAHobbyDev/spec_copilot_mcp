# spec-copilot-mcp

Local stdio MCP server for Codex that provides:

- `generate_spec`
- `lint_spec`
- `classify_failure`
- `log_incident`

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
- `alignment`: direction-to-design convergence around priorities and decisions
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
- `<codex-home>/templates/spec-copilot/interview-client-template.md`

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

## Phase Progression Gate

Before proceeding to execution, enforce iterative discovery/design revisions:

```bash
cd <repo-root>
just phase-progression-gate <task-id>
```

Current progression policy:

1. Discovery requires at least 1 revision file: `specs/discovery/<task-id>/vN.md`
2. Design requires at least 1 revision file: `specs/design/<task-id>/vN.md`
3. Latest discovery and design revisions must pass phase-appropriate lint
4. Section-by-section interview flow is the primary refinement loop inside each revision run

CI enforces this per execution spec, using the execution filename stem as `task-id`.

## Privacy Constraint

This repository forbids leaking local-environment identifiers in committed content.

- Policy: `AGENTS.md`
- Enforcement test: `tests/test_privacy_constraints.py`

## Repository Scope Constraint

This repository focuses on spec-tooling and MCP workflow support for other projects.

- Out-of-scope by default: product implementation code inside this repository (for example under `implementations/`).
- Enforcement: `scripts/enforce_spec_scope.sh` is run during pre-commit.
- Temporary override (intentional sandbox only): `PRECOMMIT_ALLOW_PRODUCT_IMPL=1`.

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

Preferred one-command deploy/update:

```bash
cd <repo-root>
just deploy-codex-mcp
```

Custom server name:

```bash
cd <repo-root>
just deploy-codex-mcp my_custom_name
```

Equivalent direct CLI command:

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
- `phase: str` (required; `discovery|alignment|design|execution`, defaults to `execution` behavior if unknown)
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

### `classify_failure`

Inputs:
- `observed_failure: str` (required)
- `violated_checks: list[str]` (optional)
- `spec_excerpt: str` (optional)

Output:
- `category: str` (`A` to `G` from failure taxonomy)
- `label: str`
- `confidence: float`
- `rationale: str`
- `matched_signals: list[str]`

### `log_incident`

Inputs:
- `title: str` (required)
- `observed_error: str` (required)
- `request_id: str` (optional)
- `timestamp_utc: str` (optional; ISO8601 preferred)
- `diagnosis: str` (optional)
- `model: str` (optional)
- `workspace: str` (optional, default `<repo-root>`)
- `additional_notes: list[str]` (optional)
- `incident_dir: str` (optional, default `support/incidents`)

Output:
- `ok: bool`
- `incident_path: str`
- `category: str`
- `label: str`
- `timestamp_utc: str`

### `start_interview`

Inputs:
- `project_root: str` (optional; when omitted/empty, tool returns `status=\"needs_input\"` with `missing_fields=[\"project_root\"]` instead of failing transport)
- `task_id: str` (required)
- `objective: str` (required)
- `layer: str` (optional; with `mode`, for example `direction`)
- `mode: str` (optional; with `layer`, for example `discovery|alignment`)
- `phase: str` (optional explicit override: `discovery|alignment|design|execution`)
- `context: str` (optional)
- `constraints: str` (optional)
- `profile_path: str` (optional)

Output:
- `schema_version: str`
- `session_id: str`
- `normalized_phase: str`
- `required_sections: list[str]`
- `active_section: str | null`
- `question: str`
- `draft_spec_text: str`

### `answer_interview`

Inputs:
- `session_id: str` (required)
- `action: str` (required; `answer|skip|revise`)
- `section: str` (required)
- `answer: str` (optional, required for `answer`)

Output:
- `schema_version: str`
- `session_id: str`
- `normalized_phase: str`
- `active_section: str | null`
- `question: str`
- `draft_spec_text: str`
- `remaining_sections: list[str]`

### `get_draft`

Inputs:
- `session_id: str` (required)

Output:
- `schema_version: str`
- `session_id: str`
- `normalized_phase: str`
- `draft_spec_text: str`

### `lint_draft`

Inputs:
- `session_id: str` (required)
- `fail_on_warning: bool` (optional)

Output:
- `schema_version: str`
- `session_id: str`
- `ok: bool`
- `phase: str`
- `normalized_phase: str`
- `failed_checks: list[dict]`
- `error_count: int`
- `warning_count: int`
- `blocking_sections: list[str]`

### `promote_phase`

Inputs:
- `session_id: str` (required)
- `target_phase: str` (required, must be immediate next phase)
- `save_revision: bool` (optional, default `true`)
- `promotion_note: str` (optional)

Output:
- `schema_version: str`
- `session_id: str`
- `from_phase: str`
- `to_phase: str`
- `saved_revision_path: str`
- `next_required_sections: list[str]`

### `abort_interview`

Inputs:
- `session_id: str` (required)
- `reason: str` (optional)

Output:
- `schema_version: str`
- `session_id: str`
- `status: str`
- `saved_session_path: str`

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

## Interactive Workflow Simulation

Run the interactive simulator to test success/failure workflow branches:

```bash
cd <repo-root>
just workflow-sim
```

You can also run scenarios non-interactively:

```bash
just workflow-sim-happy
just workflow-sim-lint-failure
just workflow-sim-gate-failure
just workflow-sim-command-failure
```

Each scenario reports expected vs observed outcome and returns non-zero only when behavior does not match the scenario expectation.

## Interactive MCP Drafting Experience

To simulate the real user experience of drafting a spec via MCP tools:

```bash
cd <repo-root>
just mcp-draft-sim
```

This flow starts the stdio MCP server, then:

1. Calls `generate_spec` to get a phase template.
2. Interrogates you section-by-section for required headers.
3. Calls `lint_spec` over MCP.
4. If lint errors remain, asks targeted follow-up questions for failing/missing sections and produces the next revision.
5. Saves the resulting draft (`.artifacts/mcp-draft/latest-<phase>.md` or phase revision path).

To create iterative phase revisions directly:

```bash
just mcp-draft-phase <task-id> discovery
just mcp-draft-phase <task-id> design
```

These commands save iterative revisions under:

- `specs/discovery/<task-id>/vN.md`
- `specs/design/<task-id>/vN.md`
