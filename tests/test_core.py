import pytest

from spec_copilot.core import generate_spec, lint_spec


def test_generate_spec_returns_expected_shape() -> None:
    result = generate_spec(
        objective="Implement a Kalshi BTC 15m loader.",
        phase="execution",
        context="Repository has existing data access layer.",
        constraints="Preserve current CLI behavior.",
    )

    assert "spec_text" in result
    assert "version_hint" in result
    assert result["phase"] == "execution"
    assert "# Role" in result["spec_text"]
    assert "# Objective" in result["spec_text"]
    assert "# Judgment Criteria" in result["spec_text"]
    assert "Implement a Kalshi BTC 15m loader." in result["spec_text"]


@pytest.mark.parametrize("phase", ["discovery", "alignment", "design", "execution"])
def test_lint_spec_passes_generated_spec(phase: str) -> None:
    generated = generate_spec(
        objective="Implement endpoint retries.",
        phase=phase,
        context="Service runs in Kubernetes.",
        constraints="No new external dependencies.",
    )
    lint = lint_spec(generated["spec_text"], phase=phase)
    assert lint["ok"] is True
    assert lint["error_count"] == 0


def test_lint_spec_fails_on_missing_required_sections() -> None:
    bad_spec = "# Objective\nOnly one section.\n"
    lint = lint_spec(bad_spec, phase="execution")
    assert lint["ok"] is False
    assert lint["error_count"] > 0
    assert any(
        item["check"] == "required_header:Role"
        for item in lint["failed_checks"]
    )
