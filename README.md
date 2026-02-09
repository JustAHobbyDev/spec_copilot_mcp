# spec-copilot-mcp

Local stdio MCP server for Codex that provides:

- `generate_spec`
- `lint_spec`

## Quick Start

```bash
cd /Users/danielschmidt/Documents/spec_copilot_mcp
uv sync --extra dev
uv run pytest
```

## Run the MCP Server Locally

```bash
cd /Users/danielschmidt/Documents/spec_copilot_mcp
uv run python spec_copilot_mcp.py
```

This runs a stdio MCP server (no HTTP port).

## Register with Codex

```bash
cd /Users/danielschmidt/Documents/spec_copilot_mcp
codex mcp add spec_copilot -- uv run --project /Users/danielschmidt/Documents/spec_copilot_mcp python /Users/danielschmidt/Documents/spec_copilot_mcp/spec_copilot_mcp.py
codex mcp list
```

Alternative config in `~/.codex/config.toml`:

```toml
[mcp_servers.spec_copilot]
command = "uv"
args = [
  "run",
  "--project",
  "/Users/danielschmidt/Documents/spec_copilot_mcp",
  "python",
  "/Users/danielschmidt/Documents/spec_copilot_mcp/spec_copilot_mcp.py",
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
