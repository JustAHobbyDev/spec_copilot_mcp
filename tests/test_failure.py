from __future__ import annotations

from pathlib import Path

from spec_copilot.failure import classify_failure, log_incident


def test_classify_failure_requirement_invention() -> None:
    result = classify_failure(
        observed_failure="Model invented extra feature and unrelated refactor.",
        violated_checks=["required_header:Non-Goals"],
        spec_excerpt="",
    )
    assert result["category"] == "A"
    assert result["confidence"] >= 0.8


def test_classify_failure_fallback() -> None:
    result = classify_failure(observed_failure="Unexpected behavior.", violated_checks=[], spec_excerpt="")
    assert result["category"] in {"D", "E", "F", "G", "A", "B", "C"}
    assert "confidence" in result


def test_classify_failure_rate_limit_signals() -> None:
    result = classify_failure(
        observed_failure=(
            "Exceeded retry limit, last status: 429 Too Many Requests; "
            "likely upstream throttling and rate limiting."
        ),
        violated_checks=[],
        spec_excerpt="",
    )
    assert result["category"] == "C"
    assert "429" in result["matched_signals"] or "too many requests" in result["matched_signals"]


def test_log_incident_writes_markdown(tmp_path: Path) -> None:
    incident_dir = tmp_path / "incidents"
    result = log_incident(
        title="Codex 429 retry exhaustion",
        observed_error="exceeded retry limit, last status: 429 Too Many Requests",
        request_id="abc-123",
        timestamp_utc="2026-02-10T00:00:00Z",
        diagnosis="Likely upstream rate limiting.",
        model="gpt-5.3-codex",
        workspace="<repo-root>",
        additional_notes=["reproduced twice", "local MCP healthy"],
        incident_dir=str(incident_dir),
    )
    assert result["ok"] is True
    out_path = Path(result["incident_path"])
    assert out_path.exists()
    text = out_path.read_text(encoding="utf-8")
    assert "Codex 429 retry exhaustion" in text
    assert "abc-123" in text
    assert "Likely upstream rate limiting." in text
