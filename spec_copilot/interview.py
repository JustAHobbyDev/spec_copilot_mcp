from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any
from uuid import uuid4

from .core import PHASE_HEADERS, generate_spec, lint_spec

SCHEMA_VERSION = "1.0"
PHASE_SEQUENCE = ("discovery", "alignment", "design", "execution")
TASK_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
REVISION_FILE_RE = re.compile(r"^v(\d+)\.md$")


def _default_session_index_path() -> Path:
    env_path = os.getenv("SPEC_COPILOT_SESSION_INDEX_PATH", "").strip()
    if env_path:
        return Path(env_path).expanduser().resolve()

    cwd = Path.cwd().resolve()
    try:
        probe_dir = cwd / ".artifacts"
        probe_dir.mkdir(parents=True, exist_ok=True)
        return probe_dir / "interview-session-index.json"
    except OSError:
        fallback = Path(tempfile.gettempdir()).resolve() / "spec-copilot" / ".artifacts"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback / "interview-session-index.json"


SESSION_INDEX_PATH = _default_session_index_path()

LAYER_MODE_TO_PHASE = {
    ("direction", "discovery"): "discovery",
    ("direction", "alignment"): "alignment",
    ("design", "design"): "design",
    ("execution", "execution"): "execution",
}


def start_interview(
    *,
    project_root: str = "",
    task_id: str,
    objective: str,
    layer: str = "",
    mode: str = "",
    phase: str = "",
    context: str = "",
    constraints: str = "",
    profile_path: str = "",
) -> dict[str, Any]:
    raw_project_root = project_root.strip()
    if not raw_project_root or raw_project_root == "<repo-root>":
        return {
            "schema_version": SCHEMA_VERSION,
            "session_id": None,
            "task_id": task_id.strip().lower() if task_id.strip() else task_id,
            "normalized_phase": None,
            "required_sections": [],
            "active_section": None,
            "question": (
                "project_root is required. Provide an explicit writable project path "
                "and call start_interview again."
            ),
            "draft_spec_text": "",
            "status": "needs_input",
            "missing_fields": ["project_root"],
            "example_args": {
                "project_root": "/path/to/target-project",
                "task_id": task_id,
                "objective": objective,
                "phase": phase or "discovery",
            },
        }

    normalized_phase = _normalize_phase_input(phase=phase, layer=layer, mode=mode)
    validated_task = _validate_task_id(task_id)
    resolved_root = _resolve_project_root(raw_project_root)

    generated = generate_spec(
        objective=objective,
        phase=normalized_phase,
        context=context,
        constraints=constraints,
    )
    required_sections = PHASE_HEADERS[normalized_phase]
    section_values = _parse_sections(str(generated["spec_text"]))
    for header in required_sections:
        section_values.setdefault(header, "")

    session_id = str(uuid4())
    session = {
        "schema_version": SCHEMA_VERSION,
        "session_id": session_id,
        "status": "in_progress",
        "project_root": str(resolved_root),
        "task_id": validated_task,
        "phase": normalized_phase,
        "objective": objective.strip(),
        "context": context,
        "constraints": constraints,
        "profile_path": profile_path,
        "required_sections": required_sections,
        "section_values": section_values,
        "active_index": 0,
        "created_at": _now_utc(),
        "updated_at": _now_utc(),
        "history": [
            {
                "at": _now_utc(),
                "event": "start_interview",
                "phase": normalized_phase,
                "task_id": validated_task,
            }
        ],
    }
    _save_session(session)

    draft = _render_sections(required_sections, section_values)
    active = _active_section(session)
    return {
        "schema_version": SCHEMA_VERSION,
        "session_id": session_id,
        "task_id": validated_task,
        "normalized_phase": normalized_phase,
        "required_sections": required_sections,
        "active_section": active,
        "question": _question_for(active),
        "draft_spec_text": draft,
        "status": session["status"],
    }


def answer_interview(
    *,
    session_id: str,
    action: str,
    section: str,
    answer: str = "",
) -> dict[str, Any]:
    session = _load_session(session_id)
    _ensure_session_in_progress(session)

    required = list(session["required_sections"])
    current = _active_section(session)
    normalized_action = action.strip().lower() or "answer"

    if normalized_action == "answer":
        if not current:
            raise ValueError("All required sections are already completed.")
        if section != current:
            raise ValueError(f"Expected section '{current}', got '{section}'.")
        clean_answer = answer.strip()
        if not clean_answer:
            raise ValueError("answer must be non-empty for action='answer'.")
        session["section_values"][section] = clean_answer
        session["active_index"] = int(session["active_index"]) + 1
    elif normalized_action == "skip":
        if not current:
            raise ValueError("All required sections are already completed.")
        if section != current:
            raise ValueError(f"Expected section '{current}', got '{section}'.")
        session["active_index"] = int(session["active_index"]) + 1
    elif normalized_action == "revise":
        if section not in required:
            raise ValueError(f"Unknown section '{section}'.")
        session["active_index"] = required.index(section)
        if answer.strip():
            session["section_values"][section] = answer.strip()
            session["active_index"] = required.index(section) + 1
    else:
        raise ValueError("action must be one of: answer, skip, revise")

    session["updated_at"] = _now_utc()
    session["history"].append(
        {
            "at": _now_utc(),
            "event": "answer_interview",
            "action": normalized_action,
            "section": section,
        }
    )
    _save_session(session)

    active = _active_section(session)
    draft = _render_sections(required, dict(session["section_values"]))
    active_index = int(session["active_index"])
    remaining = required[active_index:]
    return {
        "schema_version": SCHEMA_VERSION,
        "session_id": str(session["session_id"]),
        "normalized_phase": str(session["phase"]),
        "active_section": active,
        "question": _question_for(active),
        "draft_spec_text": draft,
        "remaining_sections": remaining,
        "status": str(session["status"]),
    }


def get_draft(*, session_id: str) -> dict[str, Any]:
    session = _load_session(session_id)
    draft = _render_sections(
        list(session["required_sections"]),
        dict(session["section_values"]),
    )
    return {
        "schema_version": SCHEMA_VERSION,
        "session_id": str(session["session_id"]),
        "normalized_phase": str(session["phase"]),
        "draft_spec_text": draft,
        "status": str(session["status"]),
    }


def lint_draft(*, session_id: str, fail_on_warning: bool = False) -> dict[str, Any]:
    session = _load_session(session_id)
    phase = str(session["phase"])
    required = list(session["required_sections"])
    draft = _render_sections(required, dict(session["section_values"]))
    base = lint_spec(draft, phase=phase)

    failed = list(base["failed_checks"])
    content_failures = _content_failures(dict(session["section_values"]), required)
    failed.extend(content_failures)

    error_count = len([item for item in failed if item["severity"] == "error"])
    warning_count = len([item for item in failed if item["severity"] == "warning"])
    ok = error_count == 0 and (warning_count == 0 if fail_on_warning else True)

    blocking_sections = _blocking_sections(failed)
    return {
        "schema_version": SCHEMA_VERSION,
        "session_id": str(session["session_id"]),
        "ok": ok,
        "phase": phase,
        "normalized_phase": phase,
        "error_count": error_count,
        "warning_count": warning_count,
        "failed_checks": failed,
        "blocking_sections": blocking_sections,
    }


def promote_phase(
    *,
    session_id: str,
    target_phase: str,
    save_revision: bool = True,
    promotion_note: str = "",
) -> dict[str, Any]:
    session = _load_session(session_id)
    _ensure_session_in_progress(session)

    current_phase = str(session["phase"])
    clean_target = target_phase.strip().lower()
    if clean_target not in PHASE_SEQUENCE:
        raise ValueError(f"Unknown target_phase '{target_phase}'.")
    expected = _next_phase(current_phase)
    if expected != clean_target:
        raise ValueError(
            f"Invalid phase transition '{current_phase}' -> '{clean_target}'. "
            f"Expected '{expected}'."
        )
    if _active_section(session) is not None:
        raise ValueError("Cannot promote phase: interview sections are not yet completed.")

    lint_payload = lint_draft(session_id=str(session["session_id"]), fail_on_warning=False)
    if int(lint_payload["error_count"]) > 0:
        raise ValueError("Cannot promote phase: current draft has lint errors.")

    root = Path(str(session["project_root"])).resolve()
    saved_revision_path = ""
    if save_revision:
        revision_path = _next_revision_path(root, current_phase, str(session["task_id"]))
        _write_file(root, revision_path, _render_sections(session["required_sections"], session["section_values"]))
        saved_revision_path = str(revision_path.relative_to(root))

    generated = generate_spec(
        objective=str(session["objective"]),
        phase=clean_target,
        context=str(session["context"]),
        constraints=str(session["constraints"]),
    )
    next_required = PHASE_HEADERS[clean_target]
    next_sections = _parse_sections(str(generated["spec_text"]))
    for header in next_required:
        previous = str(session["section_values"].get(header, "")).strip()
        if previous:
            next_sections[header] = previous
        else:
            next_sections.setdefault(header, "")

    session["phase"] = clean_target
    session["required_sections"] = next_required
    session["section_values"] = next_sections
    session["active_index"] = 0
    session["updated_at"] = _now_utc()
    session["history"].append(
        {
            "at": _now_utc(),
            "event": "promote_phase",
            "from_phase": current_phase,
            "to_phase": clean_target,
            "promotion_note": promotion_note,
            "saved_revision_path": saved_revision_path,
        }
    )
    _save_session(session)

    return {
        "schema_version": SCHEMA_VERSION,
        "session_id": str(session["session_id"]),
        "from_phase": current_phase,
        "to_phase": clean_target,
        "saved_revision_path": saved_revision_path,
        "next_required_sections": next_required,
        "status": str(session["status"]),
    }


def abort_interview(*, session_id: str, reason: str = "user_cancelled") -> dict[str, Any]:
    session = _load_session(session_id)
    session["status"] = "aborted"
    session["updated_at"] = _now_utc()
    session["history"].append(
        {
            "at": _now_utc(),
            "event": "abort_interview",
            "reason": reason,
        }
    )
    _save_session(session)

    root = Path(str(session["project_root"])).resolve()
    session_path = _session_path(root, str(session["session_id"]))
    return {
        "schema_version": SCHEMA_VERSION,
        "session_id": str(session["session_id"]),
        "status": "aborted",
        "saved_session_path": str(session_path.relative_to(root)),
    }


def _blocking_sections(failed_checks: list[dict[str, Any]]) -> list[str]:
    out: set[str] = set()
    for item in failed_checks:
        check = str(item.get("check", ""))
        if check.startswith("required_header:"):
            out.add(check.split(":", 1)[1])
        if check.startswith("required_content:"):
            out.add(check.split(":", 1)[1])
        if check == "intent_constraints_judgment_separation":
            out.update({"Intent", "Constraints", "Judgment Criteria"})
        if check == "role_first_section":
            out.add("Role")
    return sorted(out)


def _content_failures(sections: dict[str, str], required: list[str]) -> list[dict[str, Any]]:
    failures: list[dict[str, Any]] = []
    for header in required:
        value = str(sections.get(header, "")).strip()
        if value:
            continue
        failures.append(
            {
                "check": f"required_content:{header}",
                "severity": "error",
                "passed": False,
                "details": f"Section '# {header}' must be non-empty.",
            }
        )
    return failures


def _ensure_session_in_progress(session: dict[str, Any]) -> None:
    if str(session.get("status", "")) != "in_progress":
        raise ValueError(f"Session is not active (status={session.get('status')}).")


def _next_phase(current_phase: str) -> str:
    if current_phase not in PHASE_SEQUENCE:
        raise ValueError(f"Unknown current phase '{current_phase}'.")
    index = PHASE_SEQUENCE.index(current_phase)
    if index + 1 >= len(PHASE_SEQUENCE):
        raise ValueError("No next phase available after execution.")
    return PHASE_SEQUENCE[index + 1]


def _active_section(session: dict[str, Any]) -> str | None:
    required = list(session["required_sections"])
    index = int(session["active_index"])
    if index >= len(required):
        return None
    return required[index]


def _question_for(active_section: str | None) -> str:
    if not active_section:
        return "All required sections completed. Run lint_draft or promote_phase."
    return f"Provide or confirm content for section: {active_section}"


def _write_file(root: Path, path: Path, text: str) -> None:
    root_resolved = root.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    resolved_path = path.resolve()
    try:
        resolved_path.relative_to(root_resolved)
    except ValueError as exc:
        raise ValueError("Attempted write outside project_root.") from exc
    resolved_path.write_text(text, encoding="utf-8")


def _next_revision_path(root: Path, phase: str, task_id: str) -> Path:
    revision_dir = root / "specs" / phase / task_id
    revision_dir.mkdir(parents=True, exist_ok=True)
    max_revision = 0
    for path in revision_dir.glob("v*.md"):
        match = REVISION_FILE_RE.match(path.name)
        if not match:
            continue
        max_revision = max(max_revision, int(match.group(1)))
    return revision_dir / f"v{max_revision + 1}.md"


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
    return {header: "\n".join(lines).strip() for header, lines in sections.items()}


def _render_sections(headers: list[str], sections: dict[str, str]) -> str:
    parts: list[str] = []
    for header in headers:
        parts.append(f"# {header}")
        parts.append(str(sections.get(header, "")).strip())
        parts.append("")
    return "\n".join(parts).strip() + "\n"


def _normalize_phase_input(*, phase: str, layer: str, mode: str) -> str:
    clean_phase = phase.strip().lower()
    clean_layer = layer.strip().lower()
    clean_mode = mode.strip().lower()

    if clean_phase:
        if clean_phase not in PHASE_SEQUENCE:
            raise ValueError(f"Unknown phase '{phase}'.")
        if clean_layer or clean_mode:
            mapped = LAYER_MODE_TO_PHASE.get((clean_layer, clean_mode))
            if mapped != clean_phase:
                raise ValueError("Provided phase and layer/mode are inconsistent.")
        return clean_phase

    if not clean_layer and not clean_mode:
        raise ValueError("Provide either phase or layer+mode.")
    mapped = LAYER_MODE_TO_PHASE.get((clean_layer, clean_mode))
    if not mapped:
        raise ValueError(f"Unsupported layer/mode combination: {layer}:{mode}")
    return mapped


def _validate_task_id(task_id: str) -> str:
    normalized = task_id.strip().lower()
    if not normalized:
        raise ValueError("task_id must be non-empty.")
    if not TASK_ID_RE.match(normalized):
        raise ValueError("task_id must match [a-z0-9][a-z0-9_-]*")
    return normalized


def _resolve_project_root(project_root: str) -> Path:
    raw = project_root.strip()
    if not raw:
        raise ValueError("project_root must be non-empty and explicitly provided.")
    if raw == "<repo-root>":
        root = Path.cwd().resolve()
    else:
        candidate = Path(raw)
        root = candidate.resolve() if candidate.is_absolute() else (Path.cwd() / candidate).resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"project_root does not exist or is not a directory: {root}")
    if not _can_write_artifacts(root):
        raise ValueError(
            f"project_root is not writable for session artifacts: {root}. "
            "Pass a writable project_root."
        )
    return root


def _can_write_artifacts(root: Path) -> bool:
    try:
        probe = root / ".artifacts"
        probe.mkdir(parents=True, exist_ok=True)
    except OSError:
        return False
    return True


def _session_path(root: Path, session_id: str) -> Path:
    session_dir = root / "specs" / "_sessions"
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir / f"{session_id}.json"


def _load_session(session_id: str) -> dict[str, Any]:
    clean_id = session_id.strip()
    if not clean_id:
        raise ValueError("session_id must be non-empty.")

    index = _read_session_index()
    indexed_path = index.get(clean_id, "")
    if indexed_path:
        path = Path(indexed_path).resolve()
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))

    matches = list(Path.cwd().resolve().glob(f"**/specs/_sessions/{clean_id}.json"))
    if not matches:
        raise ValueError(f"Session not found: {clean_id}")
    if len(matches) > 1:
        raise ValueError(f"Session id is ambiguous across project roots: {clean_id}")

    path = matches[0].resolve()
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload


def _save_session(session: dict[str, Any]) -> None:
    root = Path(str(session["project_root"])).resolve()
    path = _session_path(root, str(session["session_id"]))
    session["updated_at"] = _now_utc()
    _write_file(root, path, json.dumps(session, indent=2, sort_keys=True) + "\n")
    index = _read_session_index()
    index[str(session["session_id"])] = str(path.resolve())
    _write_session_index(index)


def _read_session_index() -> dict[str, str]:
    if not SESSION_INDEX_PATH.exists():
        return {}
    raw = json.loads(SESSION_INDEX_PATH.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        return {str(k): str(v) for k, v in raw.items()}
    return {}


def _write_session_index(index: dict[str, str]) -> None:
    SESSION_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    SESSION_INDEX_PATH.write_text(json.dumps(index, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
