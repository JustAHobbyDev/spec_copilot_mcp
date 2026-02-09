# Codex Throttle Incident (2026-02-09)

## Summary

- Incident type: upstream API throttling (`429 Too Many Requests`)
- User-visible error: `exceeded retry limit, last status: 429 Too Many Requests`
- Status: transient; local MCP server remained healthy
- Date recorded: 2026-02-09

## Identifying Data

- Request ID: `0de40192-2cce-451b-a921-f3c5c827aeec`
- User report captured at: `2026-02-09T20:50:39Z`
- Session file:
  - `/Users/danielschmidt/.codex/sessions/2026/02/09/rollout-2026-02-09T14-42-40-019c4424-6142-7542-ba56-fd9b70e7c914.jsonl`
- Codex config at incident time:
  - model: `gpt-5.3-codex`
  - reasoning effort: `high`

## Diagnosis

- The failing call was upstream (Codex/model API), not the local MCP server.
- Why:
  - Local MCP tools in this repo are stdio + local Python logic (`generate_spec`, `lint_spec`), no outbound network calls.
  - Error string explicitly indicates retry exhaustion after repeated `429` responses.
- Interpretation:
  - Codex retried automatically and continued receiving `429`, then aborted.
  - This is consistent with request-rate or quota throttling on the upstream service.

## Evidence Checks Performed

- Searched Codex runtime logs:
  - `/Users/danielschmidt/.codex/log/codex-tui.log`
  - `/Users/danielschmidt/.codex/sessions/**/*.jsonl`
- Result:
  - The exact request ID was present in user-provided text in session history.
  - No additional persisted backend payload with that request ID was found locally.

## If It Repeats

- Capture immediately:
  - exact timestamp in UTC
  - full error text
  - request ID
  - current model + workspace
- Retry with reduced burst/concurrency.
- If persistent, escalate to Codex support with the template below.

## Support Escalation Template

```text
Subject: Repeated Codex 429 retry exhaustion (request id attached)

Observed error:
exceeded retry limit, last status: 429 Too Many Requests

Request ID:
0de40192-2cce-451b-a921-f3c5c827aeec

Timestamp (UTC):
2026-02-09T20:50:39Z

Environment:
- Codex Desktop/CLI
- Model: gpt-5.3-codex
- Repo/workspace: /Users/danielschmidt/Documents/spec_copilot_mcp

Notes:
- Local MCP server is stdio and local-only (no outbound API calls in tool logic).
- This appears to be upstream throttling after retry exhaustion.
- Please confirm which limiter/quota was hit and recommended mitigation.
```
