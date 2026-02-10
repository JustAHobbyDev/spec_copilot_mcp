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


def test_failure_tools_over_stdio(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    incident_dir = tmp_path / "incidents"

    async def _run() -> None:
        server = StdioServerParameters(
            command="uv",
            args=["run", "python", "spec_copilot_mcp.py"],
            cwd=repo_root,
        )
        async with stdio_client(server) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                listed = await session.list_tools()
                tool_names = {tool.name for tool in listed.tools}
                assert "classify_failure" in tool_names
                assert "log_incident" in tool_names

                classify_result = await session.call_tool(
                    "classify_failure",
                    {
                        "observed_failure": (
                            "Execution violated latency constraint and caused "
                            "a security violation under load."
                        ),
                        "violated_checks": ["constraint_budget"],
                        "spec_excerpt": "Latency budget and security constraints were mandatory.",
                    },
                )
                classify_payload = _extract_payload(classify_result)
                assert classify_payload["category"] == "C"
                assert float(classify_payload["confidence"]) >= 0.8

                log_result = await session.call_tool(
                    "log_incident",
                    {
                        "title": "Codex 429 retry limit exceeded",
                        "observed_error": (
                            "exceeded retry limit, last status: 429 Too Many Requests"
                        ),
                        "request_id": "0de40192-2cce-451b-a921-f3c5c827aeec",
                        "timestamp_utc": "2026-02-10T00:00:00Z",
                        "diagnosis": (
                            "Likely upstream throttling in Codex/API path "
                            "after repeated retries."
                        ),
                        "model": "gpt-5-codex",
                        "workspace": "<repo-root>",
                        "additional_notes": [
                            "mcp server remained healthy",
                            "error surfaced in Codex TUI logs",
                        ],
                        "incident_dir": str(incident_dir),
                    },
                )
                log_payload = _extract_payload(log_result)
                assert log_payload["ok"] is True
                out_path = Path(str(log_payload["incident_path"]))
                assert out_path.exists()
                assert out_path.parent == incident_dir
                text = out_path.read_text(encoding="utf-8")
                assert "0de40192-2cce-451b-a921-f3c5c827aeec" in text
                assert "429 Too Many Requests" in text
                assert "Likely upstream throttling" in text

    anyio.run(_run)
