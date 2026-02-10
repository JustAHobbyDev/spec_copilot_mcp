from __future__ import annotations

import pytest

import mcp.types as types

from spec_copilot.mcp_draft_sim import (
    _decode_prompt_text,
    _extract_tool_payload,
    _headers_needing_revision,
    _next_revision_path,
    _normalize_task_id,
    _parse_sections,
    _render_sections,
)


def test_extract_tool_payload_from_structured_content() -> None:
    result = types.CallToolResult(
        content=[types.TextContent(type="text", text="ignored")],
        structuredContent={"spec_text": "# Role\n...", "phase": "execution"},
        isError=False,
    )
    payload = _extract_tool_payload(result)
    assert payload["phase"] == "execution"


def test_extract_tool_payload_from_json_text() -> None:
    result = types.CallToolResult(
        content=[types.TextContent(type="text", text='{"ok": true, "error_count": 0}')],
        structuredContent=None,
        isError=False,
    )
    payload = _extract_tool_payload(result)
    assert payload["ok"] is True
    assert payload["error_count"] == 0


def test_extract_tool_payload_raises_on_error_result() -> None:
    result = types.CallToolResult(
        content=[types.TextContent(type="text", text="backend unavailable")],
        structuredContent=None,
        isError=True,
    )
    with pytest.raises(RuntimeError, match="backend unavailable"):
        _extract_tool_payload(result)


def test_extract_tool_payload_raises_without_structured_dict() -> None:
    result = types.CallToolResult(
        content=[types.TextContent(type="text", text="plain output")],
        structuredContent=None,
        isError=False,
    )
    with pytest.raises(RuntimeError, match="structured dict"):
        _extract_tool_payload(result)


def test_normalize_task_id() -> None:
    assert _normalize_task_id("My Blog App") == "my-blog-app"
    with pytest.raises(ValueError):
        _normalize_task_id("   ")


def test_next_revision_path_increments(tmp_path) -> None:
    first = _next_revision_path(tmp_path, "discovery", "blog")
    assert first.name == "v1.md"
    first.parent.mkdir(parents=True, exist_ok=True)
    first.write_text("v1", encoding="utf-8")
    second = _next_revision_path(tmp_path, "discovery", "blog")
    assert second.name == "v2.md"


def test_parse_and_render_sections_roundtrip() -> None:
    raw = "# Role\nEngineer\n\n# Intent\nDo work\n\n# Constraints\nNo regressions\n"
    sections = _parse_sections(raw)
    rendered = _render_sections(["Role", "Intent", "Constraints"], sections)
    assert "# Role" in rendered
    assert "# Intent" in rendered
    assert "# Constraints" in rendered
    assert "Engineer" in rendered


def test_headers_needing_revision_from_lint_checks() -> None:
    lint_payload = {
        "failed_checks": [
            {"check": "required_header:Open Questions", "severity": "error"},
            {"check": "intent_constraints_judgment_separation", "severity": "error"},
            {"check": "role_first_section", "severity": "error"},
        ]
    }
    headers = _headers_needing_revision(lint_payload)
    assert "Open Questions" in headers
    assert "Intent" in headers
    assert "Constraints" in headers
    assert "Judgment Criteria" in headers
    assert "Role" in headers


def test_decode_prompt_text_multiline_escape() -> None:
    assert _decode_prompt_text("line1\\nline2") == "line1\nline2"
