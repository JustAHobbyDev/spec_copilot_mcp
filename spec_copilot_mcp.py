from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from spec_copilot.core import generate_spec as generate_spec_impl
from spec_copilot.core import lint_spec as lint_spec_impl
from spec_copilot.failure import classify_failure as classify_failure_impl
from spec_copilot.failure import log_incident as log_incident_impl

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


def _run_stdio() -> None:
    # Keep compatibility with multiple python-sdk variants.
    if hasattr(mcp, "run_stdio"):
        mcp.run_stdio()
        return
    mcp.run(transport="stdio")


if __name__ == "__main__":
    _run_stdio()
