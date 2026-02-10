from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

from .core import generate_spec, lint_spec
from .gate import run_gate

SCENARIOS = (
    "happy-path",
    "lint-failure",
    "gate-failure",
    "command-failure",
)

MENU_CHOICES = {
    "1": "happy-path",
    "2": "lint-failure",
    "3": "gate-failure",
    "4": "command-failure",
}


@dataclass(frozen=True)
class SimulationResult:
    scenario: str
    expected: str
    observed: str
    success: bool
    detail: str
    generated_error_count: int
    canonical_error_count: int
    command_returncode: int | None


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _expected_outcome(scenario: str) -> str:
    if scenario == "happy-path":
        return "happy-path"
    if scenario == "lint-failure":
        return "lint-failure"
    if scenario == "gate-failure":
        return "gate-failure"
    if scenario == "command-failure":
        return "command-failure"
    raise ValueError(f"Unknown scenario: {scenario}")


def run_scenario(
    *,
    scenario: str,
    workspace: Path,
    phase: str = "execution",
    fail_on_warning: bool = False,
) -> SimulationResult:
    expected = _expected_outcome(scenario)
    workspace.mkdir(parents=True, exist_ok=True)

    generated = generate_spec(
        objective="Simulate end-to-end user workflow execution.",
        phase=phase,
        context="Interactive scenario simulation for spec-first flow.",
        constraints="Use uv-managed execution and preserve existing repository controls.",
    )
    generated_text = generated["spec_text"]
    if scenario == "lint-failure":
        generated_text = "# Objective\nMissing required sections.\n"

    generated_path = workspace / "generated.md"
    _write_text(generated_path, generated_text)
    generated_lint = lint_spec(generated_text, phase=phase)
    generated_error_count = generated_lint["error_count"]

    if generated_error_count > 0:
        observed = "lint-failure"
        success = observed == expected
        detail = "Generated spec lint failed."
        return SimulationResult(
            scenario=scenario,
            expected=expected,
            observed=observed,
            success=success,
            detail=detail,
            generated_error_count=generated_error_count,
            canonical_error_count=0,
            command_returncode=None,
        )

    canonical_text = generate_spec(
        objective="Canonical simulation gate spec.",
        phase=phase,
        context="Canonical validation artifact.",
        constraints="No unstated assumptions.",
    )["spec_text"]
    if scenario == "gate-failure":
        canonical_text = "# Objective\nGate should fail for this scenario.\n"

    canonical_path = workspace / "canonical.md"
    _write_text(canonical_path, canonical_text)
    gate_ok, gate_lint = run_gate(
        spec_file=canonical_path,
        phase=phase,
        fail_on_warning=fail_on_warning,
    )
    canonical_error_count = gate_lint["error_count"]

    if not gate_ok:
        observed = "gate-failure"
        success = observed == expected
        detail = "Canonical spec gate failed."
        return SimulationResult(
            scenario=scenario,
            expected=expected,
            observed=observed,
            success=success,
            detail=detail,
            generated_error_count=generated_error_count,
            canonical_error_count=canonical_error_count,
            command_returncode=None,
        )

    marker_path = workspace / "command.ok"
    if scenario == "command-failure":
        command = ["sh", "-c", "exit 7"]
    else:
        command = ["sh", "-c", f"echo ok > {marker_path}"]

    completed = subprocess.run(command, check=False)
    command_returncode = completed.returncode

    if command_returncode != 0:
        observed = "command-failure"
        success = observed == expected
        detail = f"Downstream command failed with code {command_returncode}."
        return SimulationResult(
            scenario=scenario,
            expected=expected,
            observed=observed,
            success=success,
            detail=detail,
            generated_error_count=generated_error_count,
            canonical_error_count=canonical_error_count,
            command_returncode=command_returncode,
        )

    observed = "happy-path"
    success = observed == expected and marker_path.exists()
    detail = "Downstream command executed after successful lint and gate."
    return SimulationResult(
        scenario=scenario,
        expected=expected,
        observed=observed,
        success=success,
        detail=detail,
        generated_error_count=generated_error_count,
        canonical_error_count=canonical_error_count,
        command_returncode=command_returncode,
    )


def _prompt_for_scenario() -> str:
    print("Select workflow simulation scenario:")
    print("  1) happy-path")
    print("  2) lint-failure")
    print("  3) gate-failure")
    print("  4) command-failure")
    print("  q) quit")
    while True:
        try:
            choice = input("Choice [1-4/q]: ").strip().lower()
        except EOFError as exc:
            raise RuntimeError("No input available for interactive selection.") from exc
        if choice in {"q", "quit"}:
            raise RuntimeError("Simulation cancelled by user.")
        if choice in MENU_CHOICES:
            return MENU_CHOICES[choice]
        print("Invalid choice. Enter 1, 2, 3, 4, or q.")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Interactive simulator for end-to-end workflow behavior.",
    )
    parser.add_argument(
        "--scenario",
        choices=SCENARIOS,
        help="Run a specific scenario non-interactively.",
    )
    parser.add_argument(
        "--workspace",
        default=".artifacts/workflow-sim",
        help="Directory for generated simulation artifacts.",
    )
    parser.add_argument(
        "--phase",
        default="execution",
        help="Spec phase used in simulation.",
    )
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Treat gate warnings as failures.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit result as JSON.",
    )
    args = parser.parse_args(argv)

    try:
        scenario = args.scenario or _prompt_for_scenario()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    workspace = Path(args.workspace) / scenario
    result = run_scenario(
        scenario=scenario,
        workspace=workspace,
        phase=args.phase,
        fail_on_warning=args.fail_on_warning,
    )

    if args.json:
        print(json.dumps(asdict(result), indent=2))
    else:
        print(f"scenario={result.scenario}")
        print(f"expected={result.expected}")
        print(f"observed={result.observed}")
        print(f"success={result.success}")
        print(f"generated_errors={result.generated_error_count}")
        print(f"canonical_errors={result.canonical_error_count}")
        print(f"command_returncode={result.command_returncode}")
        print(f"detail={result.detail}")

    return 0 if result.success else 1


if __name__ == "__main__":
    raise SystemExit(main())
