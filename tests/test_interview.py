from __future__ import annotations

from pathlib import Path

import pytest

from spec_copilot import interview


def _complete_required_sections(session_id: str, active_section: str | None) -> None:
    current = active_section
    while current is not None:
        result = interview.answer_interview(
            session_id=session_id,
            action="answer",
            section=current,
            answer=f"{current} content",
        )
        current = result["active_section"]


def test_interview_flow_and_phase_promotion(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(interview, "SESSION_INDEX_PATH", tmp_path / ".artifacts" / "session-index.json")
    started = interview.start_interview(
        project_root=str(tmp_path),
        task_id="static-blog-generator",
        objective="Build a static blog generator",
        layer="direction",
        mode="discovery",
        context="Use strict markdown mode.",
        constraints="Use stable Go and secure defaults.",
    )

    assert started["schema_version"] == "1.0"
    assert started["normalized_phase"] == "discovery"
    assert started["active_section"] == "Role"

    session_id = started["session_id"]
    _complete_required_sections(session_id, started["active_section"])

    linted = interview.lint_draft(session_id=session_id)
    assert linted["ok"] is True
    assert linted["error_count"] == 0

    promoted = interview.promote_phase(
        session_id=session_id,
        target_phase="alignment",
        save_revision=True,
        promotion_note="Discovery complete.",
    )
    assert promoted["from_phase"] == "discovery"
    assert promoted["to_phase"] == "alignment"

    revision_path = tmp_path / promoted["saved_revision_path"]
    assert revision_path.exists()
    assert revision_path.name == "v1.md"

    draft = interview.get_draft(session_id=session_id)
    assert draft["normalized_phase"] == "alignment"
    assert "# Current Decisions" in draft["draft_spec_text"]


def test_interview_rejects_unknown_layer_mode(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(interview, "SESSION_INDEX_PATH", tmp_path / ".artifacts" / "session-index.json")
    with pytest.raises(ValueError, match="Unsupported layer/mode"):
        interview.start_interview(
            project_root=str(tmp_path),
            task_id="task-a",
            objective="Investigate workflow",
            layer="direction",
            mode="unknown",
        )


def test_interview_blocks_phase_skip_promotion(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(interview, "SESSION_INDEX_PATH", tmp_path / ".artifacts" / "session-index.json")
    started = interview.start_interview(
        project_root=str(tmp_path),
        task_id="task-a",
        objective="Investigate workflow",
        phase="discovery",
    )
    _complete_required_sections(started["session_id"], started["active_section"])

    with pytest.raises(ValueError, match="Invalid phase transition"):
        interview.promote_phase(
            session_id=started["session_id"],
            target_phase="design",
        )


def test_interview_blocks_promotion_until_sections_completed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(interview, "SESSION_INDEX_PATH", tmp_path / ".artifacts" / "session-index.json")
    started = interview.start_interview(
        project_root=str(tmp_path),
        task_id="task-a",
        objective="Investigate workflow",
        phase="discovery",
    )
    with pytest.raises(ValueError, match="sections are not yet completed"):
        interview.promote_phase(
            session_id=started["session_id"],
            target_phase="alignment",
        )


def test_abort_interview_prevents_further_answers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(interview, "SESSION_INDEX_PATH", tmp_path / ".artifacts" / "session-index.json")
    started = interview.start_interview(
        project_root=str(tmp_path),
        task_id="task-a",
        objective="Investigate workflow",
        phase="discovery",
    )
    aborted = interview.abort_interview(session_id=started["session_id"], reason="user_cancelled")
    assert aborted["status"] == "aborted"
    assert (tmp_path / aborted["saved_session_path"]).exists()

    with pytest.raises(ValueError, match="Session is not active"):
        interview.answer_interview(
            session_id=started["session_id"],
            action="answer",
            section="Role",
            answer="Anything",
        )


def test_start_interview_missing_project_root_returns_needs_input(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(interview, "SESSION_INDEX_PATH", tmp_path / ".artifacts" / "session-index.json")
    result = interview.start_interview(
        project_root="",
        task_id="task-a",
        objective="Investigate workflow",
        phase="discovery",
    )
    assert result["status"] == "needs_input"
    assert result["session_id"] is None
    assert result["active_section"] is None
    assert result["missing_fields"] == ["project_root"]
