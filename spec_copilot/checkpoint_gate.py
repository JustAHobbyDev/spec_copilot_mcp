from __future__ import annotations

import argparse
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

PROJECT_NAME = "Spec Copilot MCP"
CHECKPOINT_TEMPLATE = """# {project} – Progress {version}

## What we’ve done
{done}

## What we’re currently working on
{working}

## Next steps
1. Verify the new changes in active workflows and CI checks.
2. Capture any follow-up risks or gaps and fold them into specs/checkpoints.
3. Continue with the next prioritized implementation task.

## Reference
For background assumptions, data sources, risks, and deferred ideas, see:
- `checkpoints/{previous}.md`
"""


@dataclass(frozen=True)
class ChangeStat:
    path: str
    added: int
    deleted: int

    @property
    def total(self) -> int:
        return self.added + self.deleted


@dataclass(frozen=True)
class CheckpointDecision:
    should_create: bool
    score: int
    reasons: list[str]


def _run_git(repo_root: Path, args: Sequence[str]) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout


def staged_paths(repo_root: Path) -> list[str]:
    output = _run_git(repo_root, ["diff", "--cached", "--name-only"])
    return [line.strip() for line in output.splitlines() if line.strip()]


def staged_numstat(repo_root: Path) -> list[ChangeStat]:
    output = _run_git(repo_root, ["diff", "--cached", "--numstat"])
    stats: list[ChangeStat] = []
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        add_s, del_s, path = parts
        added = int(add_s) if add_s.isdigit() else 0
        deleted = int(del_s) if del_s.isdigit() else 0
        stats.append(ChangeStat(path=path, added=added, deleted=deleted))
    return stats


def evaluate_checkpoint_value(paths: list[str], stats: list[ChangeStat]) -> CheckpointDecision:
    score = 0
    reasons: list[str] = []

    if "Justfile" in paths:
        score += 3
        reasons.append("Justfile changed (workflow control milestone)")

    total_line_delta = sum(item.total for item in stats)
    if total_line_delta >= 80:
        score += 2
        reasons.append("large staged diff (>=80 changed lines)")
    elif total_line_delta >= 25:
        score += 1
        reasons.append("moderate staged diff (>=25 changed lines)")

    high_impact_prefixes = ("spec_copilot/", ".github/workflows/")
    if any(path.startswith(high_impact_prefixes) for path in paths):
        score += 2
        reasons.append("core implementation or CI workflow changed")

    if any(path.startswith("tests/") for path in paths):
        score += 1
        reasons.append("test surface changed")

    governance_paths = ("support/specs/", "AGENTS.md", "README.md", "checkpoints/")
    if any(path.startswith("support/specs/") or path in governance_paths for path in paths):
        score += 1
        reasons.append("process/spec governance docs changed")

    should_create = score >= 3
    return CheckpointDecision(should_create=should_create, score=score, reasons=reasons)


def _existing_versions(repo_root: Path) -> list[tuple[int, int]]:
    versions: list[tuple[int, int]] = []
    pattern = re.compile(r"^v(\d+)\.(\d+)\.md$")
    checkpoint_dir = repo_root / "checkpoints"
    if not checkpoint_dir.exists():
        return versions

    for file in checkpoint_dir.iterdir():
        match = pattern.match(file.name)
        if match:
            versions.append((int(match.group(1)), int(match.group(2))))
    return sorted(versions)


def next_checkpoint_version(repo_root: Path) -> tuple[str, str]:
    versions = _existing_versions(repo_root)
    if not versions:
        return "v0.1", "bootstrap"
    major, minor = versions[-1]
    previous = f"v{major}.{minor}"
    return f"v{major}.{minor + 1}", previous


def _summarize_done(paths: list[str], decision: CheckpointDecision, stats: list[ChangeStat]) -> str:
    categories: list[str] = []
    if any(path.startswith("spec_copilot/") for path in paths):
        categories.append("core tooling")
    if any(path.startswith(".github/workflows/") for path in paths):
        categories.append("CI workflows")
    if any(path.startswith("tests/") for path in paths):
        categories.append("automated tests")
    if any(path.startswith("support/specs/") for path in paths):
        categories.append("spec governance docs")
    if "AGENTS.md" in paths:
        categories.append("agent constraints")
    if "README.md" in paths:
        categories.append("operator documentation")

    total_line_delta = sum(item.total for item in stats)
    category_text = ", ".join(categories) if categories else "project files"
    reason_text = "; ".join(decision.reasons) if decision.reasons else "checkpoint-worthy changes"

    return "\n".join(
        [
            f"- Updated {category_text}.",
            f"- Staged diff size: {total_line_delta} changed lines.",
            f"- Checkpoint trigger reasons: {reason_text}.",
        ]
    )


def _summarize_working(paths: list[str]) -> str:
    areas: list[str] = []
    if any(path.startswith("spec_copilot/") for path in paths):
        areas.append("stabilizing implementation behavior")
    if any(path.startswith(".github/workflows/") for path in paths):
        areas.append("keeping CI gates aligned with process rules")
    if any(path.startswith("support/") for path in paths):
        areas.append("maintaining process and policy documentation")
    if not areas:
        areas.append("consolidating the latest commit scope")
    return "\n".join(f"- {item}." for item in areas[:2])


def build_checkpoint_markdown(
    *,
    version: str,
    previous: str,
    paths: list[str],
    decision: CheckpointDecision,
    stats: list[ChangeStat],
) -> str:
    return CHECKPOINT_TEMPLATE.format(
        project=PROJECT_NAME,
        version=version,
        done=_summarize_done(paths, decision, stats),
        working=_summarize_working(paths),
        previous=previous,
    )


def create_and_stage_checkpoint(repo_root: Path, content: str, version: str) -> Path:
    checkpoint_dir = repo_root / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    output_path = checkpoint_dir / f"{version}.md"
    output_path.write_text(content, encoding="utf-8")
    _run_git(repo_root, ["add", str(output_path)])
    return output_path


def _has_staged_checkpoint(paths: list[str]) -> bool:
    return any(path.startswith("checkpoints/v") and path.endswith(".md") for path in paths)


def run_pre_commit(repo_root: Path) -> int:
    paths = staged_paths(repo_root)
    if not paths:
        print("checkpoint-gate: no staged changes; skipping")
        return 0

    if _has_staged_checkpoint(paths):
        print("checkpoint-gate: checkpoint already staged; skipping auto-create")
        return 0

    stats = staged_numstat(repo_root)
    decision = evaluate_checkpoint_value(paths, stats)
    print(f"checkpoint-gate: score={decision.score} should_create={decision.should_create}")
    if decision.reasons:
        print("checkpoint-gate: reasons=" + "; ".join(decision.reasons))

    if not decision.should_create:
        return 0

    version, previous = next_checkpoint_version(repo_root)
    content = build_checkpoint_markdown(
        version=version,
        previous=previous,
        paths=paths,
        decision=decision,
        stats=stats,
    )
    output = create_and_stage_checkpoint(repo_root, content, version)
    print(f"checkpoint-gate: created and staged {output.relative_to(repo_root)}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Checkpoint pre-commit gate.")
    parser.add_argument(
        "--repo-root",
        default=".",
        help="Repository root path (defaults to current directory).",
    )
    args = parser.parse_args(argv)
    return run_pre_commit(Path(args.repo_root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
