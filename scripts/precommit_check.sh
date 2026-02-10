#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

staged_files="$(git diff --cached --name-only)"
if [[ -z "${staged_files}" ]]; then
  echo "No staged files. Stage changes before commit."
  exit 2
fi

mode="${PRECOMMIT_MODE:-auto}"
if [[ "${mode}" != "auto" && "${mode}" != "standard" && "${mode}" != "strict" ]]; then
  echo "Invalid PRECOMMIT_MODE='${mode}'. Use auto|standard|strict."
  exit 2
fi

# Validate just availability before doing anything else.
if ! just --list >/dev/null 2>&1; then
  echo "Blocked: just is required for pre-commit checks."
  exit 2
fi

# Enforce repository scope (spec tooling only).
./scripts/enforce_spec_scope.sh

# Always run checkpoint decision logic first (may auto-stage a checkpoint).
just checkpoint-gate

# Optional enforcement: if Justfile changed and no checkpoint is staged, block unless bypassed.
if [[ "${PRECOMMIT_SKIP_CHECKPOINT:-0}" != "1" ]]; then
  if echo "${staged_files}" | rg -q '^Justfile$'; then
    if ! git diff --cached --name-only | rg -q '^checkpoints/v[0-9]+\.[0-9]+\.md$'; then
      echo "Blocked: Justfile changed without a staged checkpoint."
      echo "Stage a checkpoint file or rerun with PRECOMMIT_SKIP_CHECKPOINT=1 if intentionally batching."
      exit 2
    fi
  fi
fi

selected_mode="${mode}"
if [[ "${mode}" == "auto" ]]; then
  if echo "${staged_files}" | rg -q '^(spec_copilot/|spec_copilot_mcp\.py|tests/|scripts/|\.github/workflows/|Justfile|pyproject\.toml|uv\.lock)'; then
    selected_mode="strict"
  else
    selected_mode="standard"
  fi
fi

echo "Pre-commit mode: ${selected_mode}"

if [[ "${selected_mode}" == "strict" ]]; then
  just check-strict
else
  just check-standard
fi

echo "Pre-commit checks passed."
