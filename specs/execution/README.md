# Execution Specs

Place execution-phase specs in this directory as Markdown files (`*.md`).

CI gate behavior:

- Workflow: `.github/workflows/spec-gate.yml`
- Each `specs/execution/*.md` file must pass:
  - `uv run python -m spec_copilot.gate --spec-file <file> --phase execution`
  - `uv run python -m spec_copilot.phase_progression --task-id <execution-file-stem>`

Local gate + execution wrapper example:

```bash
uv run python -m spec_copilot.gate \
  --spec-file specs/execution/my-task.md \
  --phase execution \
  -- uv run python -m pytest -q
```

If lint fails, the command after `--` is not executed.

Progression reminder:

- Before execution, discovery and design phases must each have at least one revision for the same task id (`specs/<phase>/<task-id>/vN.md`).
- Use section interview mode to iterate within each phase revision session.
