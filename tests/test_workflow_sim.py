from __future__ import annotations

from pathlib import Path

import pytest

from spec_copilot.workflow_sim import run_scenario


@pytest.mark.parametrize(
    ("scenario", "expected"),
    [
        ("happy-path", "happy-path"),
        ("lint-failure", "lint-failure"),
        ("gate-failure", "gate-failure"),
        ("command-failure", "command-failure"),
    ],
)
def test_run_scenario_expected_outcome(
    tmp_path: Path,
    scenario: str,
    expected: str,
) -> None:
    result = run_scenario(
        scenario=scenario,
        workspace=tmp_path / scenario,
    )
    assert result.success is True
    assert result.expected == expected
    assert result.observed == expected


def test_run_scenario_raises_for_unknown_scenario(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        run_scenario(
            scenario="unknown-scenario",
            workspace=tmp_path / "unknown",
        )
