from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from spec_copilot.core import generate_spec as generate_spec_impl
from spec_copilot.core import lint_spec as lint_spec_impl
from spec_copilot.failure import classify_failure as classify_failure_impl
from spec_copilot.failure import log_incident as log_incident_impl
from spec_copilot.interview import abort_interview as abort_interview_impl
from spec_copilot.interview import answer_interview as answer_interview_impl
from spec_copilot.interview import get_draft as get_draft_impl
from spec_copilot.interview import lint_draft as lint_draft_impl
from spec_copilot.interview import promote_phase as promote_phase_impl
from spec_copilot.interview import start_interview as start_interview_impl

mcp = FastMCP(
    name="spec-copilot",
    instructions="Generate and lint implementation specs before coding.",
)


@mcp.tool()
async def generate_spec(
    objective: str,
    phase: str,
    context: str = "",
    constraints: str = "",
) -> dict:
    """Generate a structured spec scaffold for the requested implementation objective."""
    return generate_spec_impl(
        objective=objective,
        phase=phase,
        context=context,
        constraints=constraints,
    )


@mcp.tool()
async def lint_spec(spec_text: str, phase: str = "execution") -> dict:
    """Lint spec text and return pass/fail with failed checks."""
    return lint_spec_impl(spec_text=spec_text, phase=phase)


@mcp.tool()
async def classify_failure(
    observed_failure: str,
    violated_checks: list[str] | None = None,
    spec_excerpt: str = "",
) -> dict:
    """Classify a failure into taxonomy categories A-G with confidence and rationale."""
    return classify_failure_impl(
        observed_failure=observed_failure,
        violated_checks=violated_checks,
        spec_excerpt=spec_excerpt,
    )


@mcp.tool()
async def log_incident(
    title: str,
    observed_error: str,
    request_id: str = "",
    timestamp_utc: str = "",
    diagnosis: str = "",
    model: str = "",
    workspace: str = "<repo-root>",
    additional_notes: list[str] | None = None,
    incident_dir: str = "support/incidents",
) -> dict:
    """Create a support-ready incident markdown record and return its path."""
    return log_incident_impl(
        title=title,
        observed_error=observed_error,
        request_id=request_id,
        timestamp_utc=timestamp_utc,
        diagnosis=diagnosis,
        model=model,
        workspace=workspace,
        additional_notes=additional_notes,
        incident_dir=incident_dir,
    )


@mcp.tool()
async def start_interview(
    task_id: str,
    objective: str,
    project_root: str = "",
    layer: str = "",
    mode: str = "",
    phase: str = "",
    context: str = "",
    constraints: str = "",
    profile_path: str = "",
) -> dict:
    """Start a section-by-section interview session for a phase-specific spec draft."""
    return start_interview_impl(
        project_root=project_root,
        task_id=task_id,
        objective=objective,
        layer=layer,
        mode=mode,
        phase=phase,
        context=context,
        constraints=constraints,
        profile_path=profile_path,
    )


@mcp.tool()
async def answer_interview(
    session_id: str,
    action: str,
    section: str,
    answer: str = "",
) -> dict:
    """Apply a section interview action and advance or revise the draft session."""
    return answer_interview_impl(
        session_id=session_id,
        action=action,
        section=section,
        answer=answer,
    )


@mcp.tool()
async def get_draft(session_id: str) -> dict:
    """Return the current draft markdown for an interview session."""
    return get_draft_impl(session_id=session_id)


@mcp.tool()
async def lint_draft(session_id: str, fail_on_warning: bool = False) -> dict:
    """Lint the current interview draft for its active phase."""
    return lint_draft_impl(session_id=session_id, fail_on_warning=fail_on_warning)


@mcp.tool()
async def promote_phase(
    session_id: str,
    target_phase: str,
    save_revision: bool = True,
    promotion_note: str = "",
) -> dict:
    """Promote an interview session to the next phase after lint-gated checks."""
    return promote_phase_impl(
        session_id=session_id,
        target_phase=target_phase,
        save_revision=save_revision,
        promotion_note=promotion_note,
    )


@mcp.tool()
async def abort_interview(session_id: str, reason: str = "user_cancelled") -> dict:
    """Abort an interview session and persist its current state."""
    return abort_interview_impl(session_id=session_id, reason=reason)


def _run_stdio() -> None:
    # Keep compatibility with multiple python-sdk variants.
    if hasattr(mcp, "run_stdio"):
        mcp.run_stdio()
        return
    mcp.run(transport="stdio")


if __name__ == "__main__":
    _run_stdio()
