set shell := ["bash", "-euo", "pipefail", "-c"]

default:
    @just --list

sync:
    uv sync --extra dev

test:
    uv run python -m pytest -q

privacy-check:
    uv run python -m pytest -q tests/test_privacy_constraints.py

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
