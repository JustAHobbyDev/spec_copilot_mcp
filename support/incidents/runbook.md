# Codex Incident Escalation Runbook

## Purpose

Use this runbook to capture incidents in a support-ready format and escalate to Codex support when needed.

## Capture Requirements

Capture these fields exactly (no paraphrasing):

1. UTC timestamp when the error was observed.
2. Exact full error string.
3. Request ID (if present).
4. Codex client and model.
5. Workspace/repo identifier.
6. Relevant log paths checked.

Minimum evidence paths:

- `<codex-home>/log/codex-tui.log`
- `<codex-home>/sessions/**/*.jsonl`

## MCP Incident Workflow

Use the MCP tools in this order.

1. Classify failure:

```text
Tool: classify_failure
Args:
- observed_failure: <exact error string>
- violated_checks: [<optional checks>]
- spec_excerpt: <optional context>
```

2. Log incident record:

```text
Tool: log_incident
Args:
- title: <short issue title>
- observed_error: <exact error string>
- request_id: <request id>
- timestamp_utc: <ISO8601 UTC>
- diagnosis: <best current diagnosis>
- model: <model name>
- workspace: <repo-root>
- additional_notes: [<evidence notes>]
- incident_dir: support/incidents
```

3. Verify output:

- Confirm `ok=true` from `log_incident`.
- Open generated markdown and verify all identifying fields are populated.

## Escalation Criteria

Escalate to Codex support when any of the following is true:

1. Same or materially similar failure repeats.
2. Error blocks workflow completion for more than one attempt.
3. Request ID is available and diagnosis indicates upstream service behavior.

Do not escalate immediately for single, non-recurring throttle/rate-limit incidents.
Treat one-off `429`/throttle cases as anomalies unless recurrence is observed.

## Support Handoff Template

```text
Subject: <brief issue title>

Observed error:
<exact error text>

Request ID:
<request id>

Timestamp (UTC):
<timestamp>

Environment:
- Codex client: <Desktop or CLI>
- Model: <model>
- Repo/workspace: <repo-root>

Evidence checked:
- <codex-home>/log/codex-tui.log
- <codex-home>/sessions/**/*.jsonl

Diagnosis:
- <best current diagnosis>
- <local vs upstream determination>

Requested support:
- Confirm limiter/quota or backend cause.
- Recommend mitigation and retry strategy.
```

## Filing Checklist

Before closing local triage:

1. Incident markdown exists in `support/incidents/` with date-based filename.
2. Identifying data is complete and verbatim.
3. Diagnosis includes confidence and what is still unknown.
4. Escalation decision is documented (`escalated` or `monitoring`).
