# Codex Incident (<YYYY-MM-DD>)

## Summary

- Incident type:
- User-visible error:
- Status:
- Date recorded:

## Identifying Data

- Request ID:
- First observed timestamp (UTC):
- Session file:
  - `<codex-home>/sessions/...`
- Codex config at incident time:
  - model:
  - reasoning effort:
  - workspace:

## Diagnosis

- Primary diagnosis:
- Why:
  - 
  - 
- Interpretation:
  - 

## Evidence Checks Performed

- Checked logs:
  - `<codex-home>/log/codex-tui.log`
  - `<codex-home>/sessions/**/*.jsonl`
- Findings:
  - 
  - 

## If It Repeats

- Capture:
  - exact UTC timestamp
  - full error text
  - request ID
  - model/workspace
- Immediate mitigation attempted:
  - 

## Support Escalation Template

```text
Subject: <brief issue title>

Observed error:
<exact error text>

Request ID:
<request id>

Timestamp (UTC):
<timestamp>

Environment:
- Codex client:
- Model:
- Repo/workspace:

Notes:
- <key diagnosis>
- <what was checked>
- Please confirm limiter/quota hit and recommended mitigation.
```
