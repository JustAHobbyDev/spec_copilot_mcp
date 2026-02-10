from __future__ import annotations

from pathlib import Path

from spec_copilot.core import generate_spec
from spec_copilot.workflow_proof import main


def test_workflow_proof_runs_command_when_specs_pass(tmp_path: Path) -> None:
    canonical = generate_spec(
        objective="Implement deterministic workflow proof command.",
        phase="execution",
        context="Local repository test context.",
        constraints="No external dependencies.",
    )
    canonical_path = tmp_path / "canonical.md"
    canonical_path.write_text(canonical["spec_text"], encoding="utf-8")
    generated_path = tmp_path / "generated.md"
    out_path = tmp_path / "ran.txt"

    rc = main(
        [
            "--generated-spec-file",
            str(generated_path),
            "--spec-file",
            str(canonical_path),
            "--phase",
            "execution",
            "--",
            "sh",
            "-c",
            f"echo ok > {out_path}",
        ]
    )
    assert rc == 0
    assert generated_path.exists()
    assert out_path.exists()


def test_workflow_proof_does_not_run_command_when_gate_fails(tmp_path: Path) -> None:
    canonical_path = tmp_path / "bad.md"
    canonical_path.write_text("# Objective\nincomplete\n", encoding="utf-8")
    generated_path = tmp_path / "generated.md"
    out_path = tmp_path / "ran.txt"

    rc = main(
        [
            "--generated-spec-file",
            str(generated_path),
            "--spec-file",
            str(canonical_path),
            "--phase",
            "execution",
            "--",
            "sh",
            "-c",
            f"echo ok > {out_path}",
        ]
    )
    assert rc == 1
    assert generated_path.exists()
    assert not out_path.exists()
