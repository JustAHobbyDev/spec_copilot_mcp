set shell := ["bash", "-euo", "pipefail", "-c"]

default:
    @just --list

sync:
    uv sync --extra dev

test:
    uv run python -m pytest -q

workflow-proof:
    uv run python -m spec_copilot.workflow_proof -- -- just check-strict

mcp-draft-sim:
    uv run python -m spec_copilot.mcp_draft_sim --interactive --section-interview

mcp-draft-phase task_id phase="discovery":
    uv run python -m spec_copilot.mcp_draft_sim --interactive --section-interview --phase {{phase}} --task-id {{task_id}} --save-to-phase-dir

phase-progression-gate task_id:
    uv run python -m spec_copilot.phase_progression --task-id {{task_id}}

workflow-sim:
    uv run python -m spec_copilot.workflow_sim

workflow-sim-happy:
    uv run python -m spec_copilot.workflow_sim --scenario happy-path

workflow-sim-lint-failure:
    uv run python -m spec_copilot.workflow_sim --scenario lint-failure

workflow-sim-gate-failure:
    uv run python -m spec_copilot.workflow_sim --scenario gate-failure

workflow-sim-command-failure:
    uv run python -m spec_copilot.workflow_sim --scenario command-failure

privacy-check:
    uv run python -m pytest -q tests/test_privacy_constraints.py

scope-check:
    ./scripts/enforce_spec_scope.sh

checkpoint-gate:
    uv run python -m spec_copilot.checkpoint_gate --repo-root .

check-standard:
    just privacy-check

check-strict:
    just privacy-check
    just test

precommit-check mode="auto":
    PRECOMMIT_MODE={{mode}} ./scripts/precommit_check.sh

precommit-check-standard:
    just precommit-check standard

precommit-check-strict:
    just precommit-check strict

deploy-codex-mcp name="spec_copilot":
    ./scripts/deploy_codex_mcp.sh --name {{name}}
