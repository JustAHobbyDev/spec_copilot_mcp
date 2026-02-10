# M5 Feedback Log

## Entry 2026-02-10

- Project: `kalshi-15m-btc-pipeline`
- Workflow: full interview-driven spec generation completed through discovery -> alignment -> design (and continued progression in active session)
- Outcome: successful end-to-end usage in a real external project context
- Friction observed: intermittent MCP `Transport closed` during tool calls (`start_interview`, `answer_interview`) despite MCP being enabled
- Impact: medium to high (interrupts flow and can force retries/restarts, reducing confidence in interaction continuity)
- Workaround used:
  - confirm MCP registration/enabled state
  - restart Codex session when bridge appears stale
  - retry explicit tool call with identical payload
- Priority: P1
- Follow-up actions:
  - capture reproducible diagnostics around bridge stability (timestamp, tool name, payload shape, session id, state file delta)
  - verify whether failures correlate with long responses or session age
  - define operator recovery steps in user-facing quick guide

## Entry 2026-02-10 (UX)

- Project: `kalshi-15m-btc-pipeline`
- Workflow: interactive interview and progression calls in active Codex session
- Outcome: workflow is functional, but interaction ergonomics are poor for non-technical users
- Friction observed: server/client exchange is surfaced as raw JSON and user is expected to send raw JSON payloads manually
- Impact: high (adds cognitive overhead, increases input mistakes, and slows interview throughput)
- Priority: P1
- Follow-up actions:
  - add human-readable prompt mode for interview tools (plain-language question/answer wrappers over JSON)
  - return concise user-facing response text alongside structured fields (additive in `v1.0.x`)
  - define canonical “no raw JSON” prompting pattern for operators in docs/quick guide
  - add and maintain `<codex-home>/templates/spec-copilot/interview-client-template.md` as the canonical operator template
