from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import anyio
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
import mcp.types as types


def _extract_payload(result: types.CallToolResult) -> dict[str, Any]:
    if result.isError:
        parts = [item.text for item in result.content if getattr(item, "type", None) == "text"]
        detail = "\n".join(parts).strip() or "Tool returned error."
        raise RuntimeError(detail)

    if isinstance(result.structuredContent, dict):
        return result.structuredContent

    for item in result.content:
        if getattr(item, "type", None) != "text":
            continue
        raw = item.text.strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    raise RuntimeError("Tool did not return structured dict content.")


def test_interview_tools_over_stdio(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]

    async def _run() -> None:
        server = StdioServerParameters(
            command="uv",
            args=[
                "run",
                "--project",
                str(repo_root),
                "python",
                str(repo_root / "spec_copilot_mcp.py"),
            ],
            cwd=tmp_path,
        )
        async with stdio_client(server) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                listed = await session.list_tools()
                names = {tool.name for tool in listed.tools}
                required = {
                    "start_interview",
                    "answer_interview",
                    "get_draft",
                    "lint_draft",
                    "promote_phase",
                    "abort_interview",
                }
                assert required.issubset(names)

                started_result = await session.call_tool(
                    "start_interview",
                    {
                        "project_root": str(tmp_path),
                        "task_id": "static-blog-generator",
                        "objective": "Build a static blog generator",
                        "layer": "direction",
                        "mode": "discovery",
                        "context": "CommonMark with strict markdown profile.",
                        "constraints": "Use latest stable Go and security constraints.",
                    },
                )
                started = _extract_payload(started_result)
                assert started["schema_version"] == "1.0"
                assert started["normalized_phase"] == "discovery"
                session_id = started["session_id"]

                active = started["active_section"]
                while active is not None:
                    answered_result = await session.call_tool(
                        "answer_interview",
                        {
                            "session_id": session_id,
                            "action": "answer",
                            "section": active,
                            "answer": f"{active} content",
                        },
                    )
                    answered = _extract_payload(answered_result)
                    active = answered["active_section"]

                linted_result = await session.call_tool(
                    "lint_draft",
                    {"session_id": session_id, "fail_on_warning": False},
                )
                linted = _extract_payload(linted_result)
                assert linted["ok"] is True
                assert linted["error_count"] == 0

                promoted_result = await session.call_tool(
                    "promote_phase",
                    {
                        "session_id": session_id,
                        "target_phase": "alignment",
                        "save_revision": True,
                        "promotion_note": "Discovery exits satisfied.",
                    },
                )
                promoted = _extract_payload(promoted_result)
                assert promoted["from_phase"] == "discovery"
                assert promoted["to_phase"] == "alignment"
                revision = tmp_path / promoted["saved_revision_path"]
                assert revision.exists()

                draft_result = await session.call_tool("get_draft", {"session_id": session_id})
                draft = _extract_payload(draft_result)
                assert draft["normalized_phase"] == "alignment"
                assert "# Current Decisions" in draft["draft_spec_text"]

                aborted_result = await session.call_tool(
                    "abort_interview",
                    {"session_id": session_id, "reason": "test completion"},
                )
                aborted = _extract_payload(aborted_result)
                assert aborted["status"] == "aborted"
                assert (tmp_path / aborted["saved_session_path"]).exists()

    anyio.run(_run)


def test_start_interview_returns_needs_input_when_project_root_missing(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]

    async def _run() -> None:
        server = StdioServerParameters(
            command="uv",
            args=[
                "run",
                "--project",
                str(repo_root),
                "python",
                str(repo_root / "spec_copilot_mcp.py"),
            ],
            cwd="/",
        )
        async with stdio_client(server) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool(
                    "start_interview",
                    {
                        "task_id": "missing-root-task",
                        "objective": "Probe missing project root behavior",
                        "phase": "discovery",
                    },
                )
                payload = _extract_payload(result)
                assert payload["status"] == "needs_input"
                assert payload["session_id"] is None
                assert payload["active_section"] is None
                assert payload["missing_fields"] == ["project_root"]

    anyio.run(_run)
