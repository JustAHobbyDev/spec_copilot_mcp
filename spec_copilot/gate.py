from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from .core import lint_spec


def _load_spec(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Spec file not found: {path}")
    return path.read_text(encoding="utf-8")


def _format_failure_lines(lint_result: dict) -> list[str]:
    lines: list[str] = []
    for item in lint_result["failed_checks"]:
        lines.append(f"- [{item['severity']}] {item['check']}: {item['details']}")
    return lines


def run_gate(
    *,
    spec_file: Path,
    phase: str,
    fail_on_warning: bool = False,
) -> tuple[bool, dict]:
    spec_text = _load_spec(spec_file)
    lint_result = lint_spec(spec_text=spec_text, phase=phase)

    has_errors = lint_result["error_count"] > 0
    has_warnings = lint_result["warning_count"] > 0
    gate_ok = not has_errors and (not fail_on_warning or not has_warnings)

    return gate_ok, lint_result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Spec gate: fail fast if spec lint does not pass.",
    )
    parser.add_argument("--spec-file", required=True, help="Path to spec markdown/text file.")
    parser.add_argument("--phase", default="execution", help="Spec phase.")
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Treat lint warnings as gate failures.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit lint result as JSON.",
    )
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="Command to run after a successful gate. Prefix with '--'.",
    )
    args = parser.parse_args(argv)

    spec_file = Path(args.spec_file)
    try:
        gate_ok, lint_result = run_gate(
            spec_file=spec_file,
            phase=args.phase,
            fail_on_warning=args.fail_on_warning,
        )
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(lint_result, indent=2))
    else:
        print(
            f"spec={spec_file} phase={lint_result['phase']} ok={lint_result['ok']} "
            f"errors={lint_result['error_count']} warnings={lint_result['warning_count']}"
        )
        if lint_result["failed_checks"]:
            print("failed checks:")
            for line in _format_failure_lines(lint_result):
                print(line)

    if not gate_ok:
        print("spec gate: FAILED", file=sys.stderr)
        return 1

    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        print("spec gate: PASSED")
        return 0

    print(f"spec gate: PASSED; running command: {' '.join(command)}")
    completed = subprocess.run(command, check=False)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
