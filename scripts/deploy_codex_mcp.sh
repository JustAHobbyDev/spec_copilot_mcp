#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Deploy/update this repository as a local Codex MCP server.

Usage:
  ./scripts/deploy_codex_mcp.sh [--name <server-name>]

Options:
  --name <server-name>   MCP server name in Codex config (default: spec_copilot)
  -h, --help             Show this help
EOF
}

name="spec_copilot"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --name)
      name="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ -z "$name" ]]; then
  echo "Error: --name must be non-empty." >&2
  exit 2
fi

if ! command -v codex >/dev/null 2>&1; then
  echo "Error: codex CLI not found in PATH." >&2
  exit 1
fi
if ! command -v uv >/dev/null 2>&1; then
  echo "Error: uv not found in PATH." >&2
  exit 1
fi

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
server_entrypoint="$repo_root/spec_copilot_mcp.py"

if [[ ! -f "$server_entrypoint" ]]; then
  echo "Error: missing MCP entrypoint: $server_entrypoint" >&2
  exit 1
fi

echo "Deploying MCP server '$name' from $repo_root"

if codex mcp get "$name" >/dev/null 2>&1; then
  echo "Existing MCP config found for '$name'; replacing it."
  codex mcp remove "$name"
fi

codex mcp add "$name" -- \
  uv run --project "$repo_root" python "$server_entrypoint"

echo "MCP server '$name' is configured."
echo
codex mcp get "$name"
