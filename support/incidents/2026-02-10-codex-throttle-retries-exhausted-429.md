# Codex throttle retries exhausted (429) (2026-02-10)

## Summary

- Incident type: Unverifiable output (D)
- User-visible error: `exceeded retry limit, last status: 429 Too Many Requests`
- Status: open
- Interpretation: treat as one-off anomaly unless recurrence is observed.
- Date recorded: 2026-02-10

## Identifying Data

- Request ID: `0de40192-2cce-451b-a921-f3c5c827aeec`
- First observed timestamp (UTC): `2026-02-10T00:00:00Z`
- Model: `gpt-5-codex`
- Workspace: `<repo-root>`

## Diagnosis

- Primary diagnosis: Request retried until limit then failed with HTTP 429; consistent with upstream model/API rate limiting rather than local MCP failure.
- Taxonomy category: `D` (Unverifiable output)
- Classification confidence: `0.45`
- Matched signals: fallback-default

## Notes

- error observed in Codex TUI logs
- server transport was stdio
- classification category=D confidence=0.45
- this incident is currently considered anomalous; escalate trend only if it happens again

## Support Escalation Snippet

```text
Subject: Codex throttle retries exhausted (429)

Observed error:
exceeded retry limit, last status: 429 Too Many Requests

Request ID:
0de40192-2cce-451b-a921-f3c5c827aeec

Timestamp (UTC):
2026-02-10T00:00:00Z

Model:
gpt-5-codex

Workspace:
<repo-root>

Diagnosis:
Request retried until limit then failed with HTTP 429; consistent with upstream model/API rate limiting rather than local MCP failure.
```
