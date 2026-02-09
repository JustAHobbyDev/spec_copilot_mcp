from __future__ import annotations

import re
import subprocess
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

USER_PATH_PREFIXES = ["/" + "Users/", "/" + "home/"]
TOOL_HOME_SHORTCUT = "~/" + ".codex"

# These patterns indicate leaked local-environment identifiers.
FORBIDDEN_PATTERNS = [
    *(re.compile(rf"{re.escape(prefix)}[^\s`\"'<>]+") for prefix in USER_PATH_PREFIXES),
    re.compile(re.escape(TOOL_HOME_SHORTCUT)),
]


def _tracked_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return [REPO_ROOT / line for line in result.stdout.splitlines() if line.strip()]


def test_repository_contains_no_local_environment_identifiers() -> None:
    violations: list[str] = []
    for file_path in _tracked_files():
        if not file_path.is_file():
            continue
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        for pattern in FORBIDDEN_PATTERNS:
            for match in pattern.finditer(text):
                snippet = match.group(0)
                violations.append(f"{file_path.relative_to(REPO_ROOT)}: {snippet}")

    assert not violations, "Found local-environment identifiers:\n" + "\n".join(violations)
