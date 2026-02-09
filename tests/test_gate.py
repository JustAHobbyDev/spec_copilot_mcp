from __future__ import annotations

from pathlib import Path

from spec_copilot.core import generate_spec
from spec_copilot.gate import main


def test_gate_passes_for_valid_execution_spec(tmp_path: Path) -> None:
    generated = generate_spec(
        objective="Implement data loader with retries.",
        phase="execution",
        context="Service context.",
        constraints="No API changes.",
    )
    spec_path = tmp_path / "valid_spec.md"
    spec_path.write_text(generated["spec_text"], encoding="utf-8")

    rc = main(["--spec-file", str(spec_path), "--phase", "execution"])
    assert rc == 0


def test_gate_blocks_when_spec_fails(tmp_path: Path) -> None:
    spec_path = tmp_path / "bad_spec.md"
    spec_path.write_text("# Objective\nIncomplete.\n", encoding="utf-8")

    rc = main(["--spec-file", str(spec_path), "--phase", "execution"])
    assert rc == 1


def test_gate_runs_command_only_after_pass(tmp_path: Path) -> None:
    generated = generate_spec(
        objective="Implement deterministic parser.",
        phase="execution",
        context="Parser service.",
        constraints="No dependencies.",
    )
    spec_path = tmp_path / "run_spec.md"
    out_path = tmp_path / "ran.txt"
    spec_path.write_text(generated["spec_text"], encoding="utf-8")

    rc = main(
        [
            "--spec-file",
            str(spec_path),
            "--phase",
            "execution",
            "--",
            "sh",
            "-c",
            f"echo ok > {out_path}",
        ]
    )
    assert rc == 0
    assert out_path.exists()


def test_gate_does_not_run_command_if_spec_fails(tmp_path: Path) -> None:
    spec_path = tmp_path / "bad_spec.md"
    out_path = tmp_path / "ran.txt"
    spec_path.write_text("# Objective\nIncomplete.\n", encoding="utf-8")

    rc = main(
        [
            "--spec-file",
            str(spec_path),
            "--phase",
            "execution",
            "--",
            "sh",
            "-c",
            f"echo ok > {out_path}",
        ]
    )
    assert rc == 1
    assert not out_path.exists()
