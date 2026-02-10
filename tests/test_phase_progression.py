from __future__ import annotations

from pathlib import Path

from spec_copilot.core import generate_spec
from spec_copilot.phase_progression import evaluate_progression


def _write_phase_revision(
    repo_root: Path,
    phase: str,
    task_id: str,
    version: int,
    *,
    valid: bool = True,
) -> None:
    phase_dir = repo_root / "specs" / phase / task_id
    phase_dir.mkdir(parents=True, exist_ok=True)
    target = phase_dir / f"v{version}.md"
    if valid:
        content = generate_spec(
            objective=f"{phase} revision {version}",
            phase=phase,
            context="context",
            constraints="constraints",
        )["spec_text"]
    else:
        content = "# Objective\nincomplete\n"
    target.write_text(content, encoding="utf-8")


def test_phase_progression_fails_without_revisions(tmp_path: Path) -> None:
    report = evaluate_progression(repo_root=tmp_path, task_id="task-a")
    assert report.ok is False
    assert any("no revision files found" in failure for failure in report.failures)


def test_phase_progression_configurable_minimum_still_enforced_when_requested(tmp_path: Path) -> None:
    _write_phase_revision(tmp_path, "discovery", "task-a", 1)
    _write_phase_revision(tmp_path, "design", "task-a", 1)
    report = evaluate_progression(repo_root=tmp_path, task_id="task-a", min_revisions=2)
    assert report.ok is False
    assert any("discovery: requires >=" in failure for failure in report.failures)
    assert any("design: requires >=" in failure for failure in report.failures)


def test_phase_progression_passes_with_single_valid_revision_per_phase_by_default(tmp_path: Path) -> None:
    _write_phase_revision(tmp_path, "discovery", "task-a", 1)
    _write_phase_revision(tmp_path, "design", "task-a", 1)
    report = evaluate_progression(repo_root=tmp_path, task_id="task-a")
    assert report.ok is True
    assert report.failures == []


def test_phase_progression_fails_when_latest_revision_lint_fails(tmp_path: Path) -> None:
    _write_phase_revision(tmp_path, "discovery", "task-a", 1)
    _write_phase_revision(tmp_path, "design", "task-a", 1)
    _write_phase_revision(tmp_path, "discovery", "task-a", 2, valid=False)
    report = evaluate_progression(repo_root=tmp_path, task_id="task-a")
    assert report.ok is False
    assert any("latest revision lint has" in failure for failure in report.failures)
