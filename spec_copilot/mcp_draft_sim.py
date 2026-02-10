from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Sequence

import anyio
import mcp.types as types
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from .core import PHASE_HEADERS

PHASES = tuple(PHASE_HEADERS.keys())
REVISION_FILE_RE = re.compile(r"^v(\d+)\.md$")


def _prompt(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{prompt}{suffix}: ").strip()
    if not value and default is not None:
        return default
    return value


def _prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(f"{prompt}: ").strip()
        if value:
            return value
        print("Value is required.")


def _select_phase(default: str = "execution") -> str:
    print("Select phase:")
    print("  1) discovery")
    print("  2) alignment")
    print("  3) design")
    print("  4) execution")
    raw = _prompt("Choice 1-4", default="4")
    if raw == "1":
        return "discovery"
    if raw == "2":
        return "alignment"
    if raw == "3":
        return "design"
    if raw == "4":
        return "execution"
    if raw in PHASES:
        return raw
    print(f"Unknown phase '{raw}', defaulting to {default}.")
    return default


def _parse_sections(spec_text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for raw in spec_text.splitlines():
        line = raw.rstrip()
        if line.startswith("# "):
            current = line[2:].strip()
            sections.setdefault(current, [])
            continue
        if current is not None:
            sections[current].append(line)
    return {header: "\n".join(body).strip() for header, body in sections.items()}


def _render_sections(headers: Sequence[str], sections: dict[str, str]) -> str:
    parts: list[str] = []
    for header in headers:
        parts.append(f"# {header}")
        parts.append((sections.get(header) or "").strip())
        parts.append("")
    return "\n".join(parts).strip() + "\n"


def _decode_prompt_text(raw: str) -> str:
    return raw.replace("\\n", "\n").strip()


def _headers_needing_revision(lint_payload: dict[str, Any]) -> list[str]:
    headers: set[str] = set()
    for item in lint_payload.get("failed_checks", []):
        check = str(item.get("check", ""))
        if check.startswith("required_header:"):
            headers.add(check.split(":", 1)[1])
        elif check == "intent_constraints_judgment_separation":
            headers.update({"Intent", "Constraints", "Judgment Criteria"})
        elif check == "role_first_section":
            headers.add("Role")
    return sorted(headers)


def _prompt_section_value(header: str, current: str) -> str:
    preview = current.splitlines()[0] if current else ""
    if preview:
        print(f"{header} current: {preview[:120]}")
    raw = _prompt(f"{header} (enter keeps current; use \\n for line breaks)", default="")
    if not raw:
        return current
    return _decode_prompt_text(raw)


def _interview_sections(
    *,
    section_order: Sequence[str],
    sections: dict[str, str],
    target_headers: Sequence[str],
) -> dict[str, str]:
    target_set = set(target_headers)
    updated = dict(sections)
    for header in section_order:
        if header not in target_set:
            continue
        updated[header] = _prompt_section_value(header, updated.get(header, ""))
    return updated


def _extract_tool_payload(result: types.CallToolResult) -> dict[str, Any]:
    if result.isError:
        text_parts = []
        for item in result.content:
            if getattr(item, "type", None) == "text":
                text_parts.append(item.text)
        detail = "\n".join(text_parts).strip() or "Tool returned error."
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


def _print_lint(lint_payload: dict[str, Any]) -> None:
    ok = lint_payload.get("ok")
    errors = lint_payload.get("error_count")
    warnings = lint_payload.get("warning_count")
    print(f"Lint: ok={ok} errors={errors} warnings={warnings}")
    for item in lint_payload.get("failed_checks", []):
        check = item.get("check")
        severity = item.get("severity")
        details = item.get("details")
        print(f"- [{severity}] {check}: {details}")


def _default_output_path(phase: str) -> Path:
    return Path(".artifacts") / "mcp-draft" / f"latest-{phase}.md"


def _normalize_task_id(value: str) -> str:
    lowered = value.strip().lower()
    slug = re.sub(r"[^a-z0-9_-]+", "-", lowered)
    slug = slug.strip("-_")
    if not slug:
        raise ValueError("task_id must contain at least one alphanumeric character")
    return slug


def _next_revision_path(repo_root: Path, phase: str, task_id: str) -> Path:
    phase_dir = repo_root / "specs" / phase / task_id
    phase_dir.mkdir(parents=True, exist_ok=True)
    max_revision = 0
    for path in phase_dir.glob("v*.md"):
        match = REVISION_FILE_RE.match(path.name)
        if not match:
            continue
        max_revision = max(max_revision, int(match.group(1)))
    return phase_dir / f"v{max_revision + 1}.md"


def _save_spec(spec_text: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(spec_text, encoding="utf-8")
    print(f"Saved draft spec to: {out_path}")


async def _ensure_required_tools(session: ClientSession) -> None:
    tools = await session.list_tools()
    names = {tool.name for tool in tools.tools}
    required = {"generate_spec", "lint_spec"}
    if not required.issubset(names):
        missing = sorted(required - names)
        raise RuntimeError(f"MCP server missing required tools: {', '.join(missing)}")


async def _call_generate(
    session: ClientSession,
    *,
    objective: str,
    phase: str,
    context: str,
    constraints: str,
) -> dict[str, Any]:
    generate_result = await session.call_tool(
        "generate_spec",
        {
            "objective": objective,
            "phase": phase,
            "context": context,
            "constraints": constraints,
        },
    )
    return _extract_tool_payload(generate_result)


async def _call_lint(session: ClientSession, *, spec_text: str, phase: str) -> dict[str, Any]:
    lint_result = await session.call_tool(
        "lint_spec",
        {
            "spec_text": spec_text,
            "phase": phase,
        },
    )
    return _extract_tool_payload(lint_result)


async def _run_once(
    session: ClientSession,
    *,
    objective: str,
    phase: str,
    context: str,
    constraints: str,
    repo_root: Path,
    task_id: str | None,
    save_to_phase_dir: bool,
    save_path: Path | None,
    interview_mode: bool,
    max_rounds: int,
) -> int:
    await _ensure_required_tools(session)
    generated_payload = await _call_generate(
        session,
        objective=objective,
        phase=phase,
        context=context,
        constraints=constraints,
    )
    spec_text = str(generated_payload.get("spec_text", "")).strip()
    if not spec_text:
        raise RuntimeError("Generated payload missing spec_text.")
    resolved_phase = str(generated_payload.get("phase", phase))
    section_order = PHASE_HEADERS.get(resolved_phase, PHASE_HEADERS["execution"])
    sections = _parse_sections(spec_text)
    for header in section_order:
        sections.setdefault(header, "")

    round_index = 1
    lint_payload: dict[str, Any] = {}
    while True:
        if interview_mode:
            if round_index == 1:
                target_headers = list(section_order)
                print("\nInterview round 1: fill/confirm each required section.")
            else:
                target_headers = _headers_needing_revision(lint_payload)
                if not target_headers:
                    target_headers = list(section_order)
                else:
                    target_headers = [h for h in section_order if h in set(target_headers)]
                print(
                    f"\nInterview round {round_index}: revise sections -> {', '.join(target_headers)}"
                )
            sections = _interview_sections(
                section_order=section_order,
                sections=sections,
                target_headers=target_headers,
            )

        spec_text = _render_sections(section_order, sections)
        lint_payload = await _call_lint(session, spec_text=spec_text, phase=resolved_phase)

        print(f"\n=== Draft Spec (round {round_index}) ===")
        print(spec_text)
        print("\n=== Lint Result ===")
        _print_lint(lint_payload)

        if save_to_phase_dir:
            if resolved_phase == "execution":
                raise RuntimeError(
                    "save_to_phase_dir is only supported for discovery/alignment/design phases."
                )
            if not task_id:
                raise RuntimeError("task_id is required when save_to_phase_dir is enabled.")
            revision_path = _next_revision_path(repo_root, resolved_phase, task_id)
            _save_spec(spec_text, revision_path)

        has_errors = int(lint_payload.get("error_count", 1)) > 0
        if not has_errors:
            break
        if not interview_mode:
            break
        if round_index >= max_rounds:
            print(f"Reached max rounds ({max_rounds}) with remaining lint errors.")
            break
        continue_edit = _prompt("Lint errors remain. Revise targeted sections? (y/n)", default="y")
        if continue_edit.strip().lower() in {"n", "no"}:
            break
        round_index += 1

    if not save_to_phase_dir:
        out_path = save_path or _default_output_path(resolved_phase)
        _save_spec(spec_text, out_path)
    return 0 if int(lint_payload.get("error_count", 1)) == 0 else 1


async def _run(args: argparse.Namespace) -> int:
    repo_root = Path(__file__).resolve().parents[1]
    server = StdioServerParameters(
        command="uv",
        args=["run", "python", "spec_copilot_mcp.py"],
        cwd=repo_root,
    )

    objective = args.objective
    phase = args.phase
    context = args.context
    constraints = args.constraints
    task_id = args.task_id
    save_to_phase_dir = args.save_to_phase_dir
    interview_mode = args.section_interview or args.interactive

    if args.interactive or not objective:
        print("MCP Draft Simulation (real stdio MCP calls)")
        objective = objective or _prompt_non_empty("Objective")
        phase = phase or _select_phase()
        context = context or _prompt("Context", default="No additional context provided.")
        constraints = constraints or _prompt("Constraints", default="No explicit constraints provided.")
        if phase in {"discovery", "alignment", "design"} and not args.save_path:
            save_to_phase_raw = _prompt("Save as phase revision? (y/n)", default="y").lower()
            save_to_phase_dir = save_to_phase_raw not in {"n", "no"}
            if save_to_phase_dir and not task_id:
                task_default = _normalize_task_id(objective)
                task_id = _normalize_task_id(_prompt("Task ID", default=task_default))

    if not objective:
        raise RuntimeError("Objective is required.")
    phase = phase or "execution"

    if task_id:
        task_id = _normalize_task_id(task_id)
    if save_to_phase_dir and args.save_path:
        raise RuntimeError("save_to_phase_dir and save_path are mutually exclusive.")
    if save_to_phase_dir and phase == "execution":
        raise RuntimeError("save_to_phase_dir is only valid for discovery/alignment/design phases.")
    if save_to_phase_dir and not task_id:
        raise RuntimeError("task_id is required when save_to_phase_dir is enabled.")
    if args.max_rounds < 1:
        raise RuntimeError("max_rounds must be >= 1")

    save_path = Path(args.save_path) if args.save_path else None

    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            return await _run_once(
                session,
                objective=objective,
                phase=phase,
                context=context or "",
                constraints=constraints or "",
                repo_root=repo_root,
                task_id=task_id,
                save_to_phase_dir=save_to_phase_dir,
                save_path=save_path,
                interview_mode=interview_mode,
                max_rounds=args.max_rounds,
            )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Interactively draft a spec by calling MCP tools over stdio.",
    )
    parser.add_argument("--objective", help="Spec objective.")
    parser.add_argument(
        "--phase",
        choices=PHASES,
        help="Spec phase.",
    )
    parser.add_argument("--context", help="Context text.")
    parser.add_argument("--constraints", help="Constraint text.")
    parser.add_argument("--task-id", help="Task identifier used for phase revision storage.")
    parser.add_argument(
        "--save-path",
        help="Optional output path for generated spec.",
    )
    parser.add_argument(
        "--save-to-phase-dir",
        action="store_true",
        help="Save discovery/alignment/design drafts as versioned phase revisions under specs/<phase>/<task-id>/vN.md.",
    )
    parser.add_argument(
        "--section-interview",
        action="store_true",
        help="Run section-by-section interrogation and targeted revision loop.",
    )
    parser.add_argument(
        "--max-rounds",
        type=int,
        default=3,
        help="Maximum section-revision rounds when lint errors remain.",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Force interactive prompts even when flags are provided.",
    )
    args = parser.parse_args(argv)
    return anyio.run(_run, args)


if __name__ == "__main__":
    raise SystemExit(main())
