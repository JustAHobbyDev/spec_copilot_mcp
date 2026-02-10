from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from .core import generate_spec, lint_spec
from .gate import run_gate

DEFAULT_OBJECTIVE = "Validate the end-to-end spec-first implementation workflow."
DEFAULT_CONTEXT = (
    "Repository contains MCP tools for spec generation/linting and local pre-commit/CI gates."
)
DEFAULT_CONSTRAINTS = (
    "Use uv-managed Python commands, preserve existing checks, and avoid local-environment identifiers."
)


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _print_lint(prefix: str, lint_result: dict) -> None:
    print(
        f"{prefix}: ok={lint_result['ok']} errors={lint_result['error_count']} "
        f"warnings={lint_result['warning_count']}"
    )
    for item in lint_result["failed_checks"]:
        print(f"{prefix}: - [{item['severity']}] {item['check']}: {item['details']}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run a user-facing workflow proof (generate/lint/gate/execute).",
    )
    parser.add_argument(
        "--generated-spec-file",
        default=".artifacts/workflow-proof.generated.md",
        help="Where to write the generated execution spec draft.",
    )
    parser.add_argument(
        "--spec-file",
        default="specs/execution/workflow-proof.md",
        help="Canonical execution spec used by the gate.",
    )
    parser.add_argument(
        "--phase",
        default="execution",
        help="Spec phase used for linting and gate checks.",
    )
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Fail gate when warnings are present.",
    )
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="Command to run after gate success. Prefix with '--'.",
    )
    args = parser.parse_args(argv)

    generated = generate_spec(
        objective=DEFAULT_OBJECTIVE,
        phase=args.phase,
        context=DEFAULT_CONTEXT,
        constraints=DEFAULT_CONSTRAINTS,
    )
    generated_path = Path(args.generated_spec_file)
    _write_text(generated_path, generated["spec_text"])
    generated_lint = lint_spec(generated["spec_text"], phase=args.phase)
    _print_lint("generated-spec", generated_lint)
    if generated_lint["error_count"] > 0:
        print("workflow-proof: generated spec failed lint", file=sys.stderr)
        return 1

    gate_ok, gate_lint = run_gate(
        spec_file=Path(args.spec_file),
        phase=args.phase,
        fail_on_warning=args.fail_on_warning,
    )
    _print_lint("canonical-spec", gate_lint)
    if not gate_ok:
        print("workflow-proof: canonical spec gate failed", file=sys.stderr)
        return 1

    command = list(args.command)
    while command and command[0] == "--":
        command = command[1:]
    if not command:
        print("workflow-proof: completed (no command provided)")
        return 0

    print(f"workflow-proof: running command: {' '.join(command)}")
    completed = subprocess.run(command, check=False)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
