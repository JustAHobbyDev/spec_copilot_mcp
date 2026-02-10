from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from .core import lint_spec

PHASES = ("discovery", "design")
REVISION_FILE_RE = re.compile(r"^v(\d+)\.md$")
TASK_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


@dataclass(frozen=True)
class PhaseProgress:
    phase: str
    revisions: int
    latest_file: Path | None
    lint_error_count: int
    lint_warning_count: int
    ok: bool
    failures: list[str]


@dataclass(frozen=True)
class ProgressionReport:
    task_id: str
    min_revisions: int
    ok: bool
    phases: list[PhaseProgress]
    failures: list[str]


def validate_task_id(task_id: str) -> str:
    normalized = task_id.strip().lower()
    if not normalized:
        raise ValueError("task_id must be non-empty")
    if not TASK_ID_RE.match(normalized):
        raise ValueError("task_id must match [a-z0-9][a-z0-9_-]*")
    return normalized


def _phase_dir(repo_root: Path, phase: str, task_id: str) -> Path:
    return repo_root / "specs" / phase / task_id


def _revision_number(path: Path) -> int:
    match = REVISION_FILE_RE.match(path.name)
    if not match:
        return -1
    return int(match.group(1))


def _list_revisions(repo_root: Path, phase: str, task_id: str) -> list[Path]:
    phase_dir = _phase_dir(repo_root, phase, task_id)
    if not phase_dir.exists():
        return []
    files = [p for p in phase_dir.glob("v*.md") if REVISION_FILE_RE.match(p.name)]
    return sorted(files, key=_revision_number)


def evaluate_progression(
    *,
    repo_root: Path,
    task_id: str,
    min_revisions: int = 1,
    fail_on_warning: bool = False,
) -> ProgressionReport:
    normalized_task = validate_task_id(task_id)
    phase_progresses: list[PhaseProgress] = []
    global_failures: list[str] = []

    for phase in PHASES:
        failures: list[str] = []
        revisions = _list_revisions(repo_root, phase, normalized_task)
        latest = revisions[-1] if revisions else None
        lint_error_count = 0
        lint_warning_count = 0

        if latest is None:
            failures.append(f"{phase}: no revision files found")
        else:
            if len(revisions) < min_revisions:
                failures.append(
                    f"{phase}: requires >= {min_revisions} revisions, found {len(revisions)}"
                )
            lint_result = lint_spec(latest.read_text(encoding="utf-8"), phase=phase)
            lint_error_count = int(lint_result["error_count"])
            lint_warning_count = int(lint_result["warning_count"])
            if lint_error_count > 0:
                failures.append(f"{phase}: latest revision lint has {lint_error_count} errors")
            if fail_on_warning and lint_warning_count > 0:
                failures.append(
                    f"{phase}: latest revision lint has {lint_warning_count} warnings (fail_on_warning enabled)"
                )

        ok = len(failures) == 0
        phase_progresses.append(
            PhaseProgress(
                phase=phase,
                revisions=len(revisions),
                latest_file=latest,
                lint_error_count=lint_error_count,
                lint_warning_count=lint_warning_count,
                ok=ok,
                failures=failures,
            )
        )
        global_failures.extend(failures)

    return ProgressionReport(
        task_id=normalized_task,
        min_revisions=min_revisions,
        ok=len(global_failures) == 0,
        phases=phase_progresses,
        failures=global_failures,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Gate phase progression: require discovery/design phase specs before execution.",
    )
    parser.add_argument("--task-id", required=True, help="Task identifier (slug).")
    parser.add_argument(
        "--repo-root",
        default=".",
        help="Repository root path (defaults to current directory).",
    )
    parser.add_argument(
        "--min-revisions",
        type=int,
        default=1,
        help="Minimum required revision files per pre-execution phase.",
    )
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Treat lint warnings in discovery/design latest revision as failures.",
    )
    args = parser.parse_args(argv)

    report = evaluate_progression(
        repo_root=Path(args.repo_root).resolve(),
        task_id=args.task_id,
        min_revisions=args.min_revisions,
        fail_on_warning=args.fail_on_warning,
    )
    print(
        f"task={report.task_id} ok={report.ok} min_revisions={report.min_revisions} "
        f"fail_on_warning={args.fail_on_warning}"
    )
    for phase in report.phases:
        latest = (
            str(phase.latest_file).replace(str(Path(args.repo_root).resolve()) + "/", "")
            if phase.latest_file
            else "none"
        )
        print(
            f"phase={phase.phase} revisions={phase.revisions} latest={latest} "
            f"errors={phase.lint_error_count} warnings={phase.lint_warning_count} ok={phase.ok}"
        )
    if report.failures:
        print("failures:")
        for failure in report.failures:
            print(f"- {failure}")
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
