from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from spec_copilot.core import generate_spec as generate_spec_impl
from spec_copilot.core import lint_spec as lint_spec_impl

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


def _run_stdio() -> None:
    # Keep compatibility with multiple python-sdk variants.
    if hasattr(mcp, "run_stdio"):
        mcp.run_stdio()
        return
    mcp.run(transport="stdio")


if __name__ == "__main__":
    _run_stdio()
