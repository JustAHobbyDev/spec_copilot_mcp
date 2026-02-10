#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

just --list >/dev/null
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit

echo "Installed git hooks from .githooks/"
