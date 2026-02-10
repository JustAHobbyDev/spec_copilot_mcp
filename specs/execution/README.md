# Execution Specs

Place execution-phase specs in this directory as Markdown files (`*.md`).

CI gate behavior:

- Workflow: `.github/workflows/spec-gate.yml`
- Each `specs/execution/*.md` file must pass:
  - `uv run python -m spec_copilot.gate --spec-file <file> --phase execution`

Local gate + execution wrapper example:

```bash
uv run python -m spec_copilot.gate \
  --spec-file specs/execution/my-task.md \
  --phase execution \
  -- uv run python -m pytest -q
```

If lint fails, the command after `--` is not executed.
