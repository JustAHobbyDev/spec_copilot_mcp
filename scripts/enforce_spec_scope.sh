#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

if [[ "${PRECOMMIT_ALLOW_PRODUCT_IMPL:-0}" == "1" ]]; then
  echo "Scope check bypassed (PRECOMMIT_ALLOW_PRODUCT_IMPL=1)."
  exit 0
fi

staged_files="$(git diff --cached --name-only)"
if [[ -z "${staged_files}" ]]; then
  exit 0
fi

if echo "${staged_files}" | rg -q '^implementations/'; then
  echo "Blocked: staged files under implementations/ violate repo scope."
  echo "This repository is for spec tooling and MCP workflow support, not product implementation code."
  echo "If this is an intentional temporary sandbox, rerun with PRECOMMIT_ALLOW_PRODUCT_IMPL=1."
  exit 2
fi

exit 0
