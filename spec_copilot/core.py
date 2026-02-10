from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

PHASE_GUIDANCE = {
    "discovery": "Clarify unknowns, map constraints, and identify viable approaches.",
    "alignment": "Convert discovery outcomes into clear decision priorities and success boundaries.",
    "design": "Define architecture, interfaces, and implementation boundaries.",
    "execution": "Translate plan into concrete implementation and validation steps.",
}

PHASE_HEADERS = {
    "discovery": [
        "Role",
        "Intent",
        "Context",
        "Constraints",
        "Output Request",
        "Judgment Criteria",
        "Assumptions",
        "Open Questions",
        "Risks",
    ],
    "design": [
        "Role",
        "Intent",
        "Current Decisions",
        "Open Questions",
        "Constraints",
        "Candidate Designs",
        "Validation Plan",
        "Judgment Criteria",
    ],
    "alignment": [
        "Role",
        "Intent",
        "Current Decisions",
        "Open Questions",
        "Constraints",
        "Candidate Designs",
        "Validation Plan",
        "Judgment Criteria",
    ],
    "execution": [
        "Role",
        "Spec Version",
        "Objective",
        "Intent",
        "Inputs",
        "Outputs",
        "Constraints",
        "Invariants",
        "Non-Goals",
        "Edge Cases",
        "Request",
        "Judgment Criteria",
    ],
}


@dataclass(frozen=True)
class LintCheck:
    check: str
    severity: str
    passed: bool
    details: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "check": self.check,
            "severity": self.severity,
            "passed": self.passed,
            "details": self.details,
        }


def _normalize_phase(phase: str) -> str:
    normalized = phase.strip().lower()
    if normalized in PHASE_GUIDANCE:
        return normalized
    return "execution"


def _non_empty_lines(value: str) -> list[str]:
    return [line.rstrip() for line in value.splitlines() if line.strip()]


def _parse_sections(spec_text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current_header: str | None = None

    for raw_line in spec_text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("# "):
            current_header = line[2:].strip()
            sections.setdefault(current_header, [])
            continue
        if current_header is not None:
            sections[current_header].append(line)

    return {header: "\n".join(body).strip() for header, body in sections.items()}


def _bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def generate_spec(
    objective: str,
    phase: str,
    context: str = "",
    constraints: str = "",
) -> dict[str, Any]:
    clean_objective = objective.strip()
    if not clean_objective:
        raise ValueError("objective must be non-empty")

    normalized_phase = _normalize_phase(phase)
    spec_date = date.today().isoformat()
    version_hint = f"{normalized_phase}-v1-{spec_date}"

    context_value = context.strip() or "No additional context provided."
    constraints_value = constraints.strip() or "No explicit constraints provided."

    if normalized_phase == "discovery":
        spec_parts = [
            "# Role",
            "You are a research collaborator with strong opinions and permission to speculate.",
            "",
            "# Intent",
            f"We are exploring: {clean_objective}",
            "",
            "# Context",
            context_value,
            "",
            "# Constraints",
            constraints_value,
            "",
            "# Output Request",
            _bullets(
                [
                    "Enumerate design considerations.",
                    "Identify hidden assumptions.",
                    "Propose alternative approaches.",
                    "Flag risks and unknowns.",
                ]
            ),
            "",
            "# Judgment Criteria",
            "A good output increases understanding and surfaces non-obvious issues.",
            "",
            "# Assumptions",
            _bullets(
                [
                    "Some requirements remain intentionally fuzzy.",
                    "Unknowns should be surfaced before narrowing scope.",
                ]
            ),
            "",
            "# Open Questions",
            _bullets(
                [
                    "Which unknowns block convergence to design?",
                    "Which assumptions are highest risk?",
                ]
            ),
            "",
            "# Risks",
            _bullets(
                [
                    "Premature narrowing may hide better approaches.",
                    "Unstated constraints can invalidate conclusions.",
                ]
            ),
        ]
    elif normalized_phase == "alignment":
        spec_parts = [
            "# Role",
            "You are a direction-to-design alignment facilitator.",
            "",
            "# Intent",
            f"Convert discovery outcomes into decision-ready priorities for: {clean_objective}",
            "",
            "# Current Decisions",
            _bullets(
                [
                    "Decision priorities: what matters most and why.",
                    "Out-of-bounds options: what should not be pursued further.",
                ]
            ),
            "",
            "# Open Questions",
            _bullets(
                [
                    "Which unresolved items block design commitment?",
                    "What evidence is still required before design lock-in?",
                ]
            ),
            "",
            "# Constraints",
            constraints_value,
            "",
            "# Candidate Designs",
            _bullets(
                [
                    "Candidate A: direction that optimizes speed-to-learn.",
                    "Candidate B: direction that optimizes implementation reliability.",
                ]
            ),
            "",
            "# Validation Plan",
            _bullets(
                [
                    "Define concrete checks to select one design direction.",
                    "Set explicit stop conditions for unresolved ambiguity.",
                ]
            ),
            "",
            "# Judgment Criteria",
            "Prefer explicit priorities, tradeoffs, and falsifiability over broad exploration.",
            "",
            "# Context",
            context_value,
        ]
    elif normalized_phase == "design":
        spec_parts = [
            "# Role",
            "You are a systems engineer assisting with design refinement.",
            "",
            "# Intent",
            f"Convert current understanding into a concrete, testable direction for: {clean_objective}",
            "",
            "# Current Decisions",
            _bullets(
                [
                    "Accepted assumptions: list what is treated as true for now.",
                    "Rejected approaches: include reasons and tradeoffs.",
                ]
            ),
            "",
            "# Open Questions",
            _bullets(
                [
                    "What must be validated before implementation?",
                    "Which design choice has the highest downside if wrong?",
                ]
            ),
            "",
            "# Constraints",
            constraints_value,
            "",
            "# Candidate Designs",
            _bullets(
                [
                    "Candidate A: optimize for implementation speed.",
                    "Candidate B: optimize for robustness and maintainability.",
                ]
            ),
            "",
            "# Validation Plan",
            _bullets(
                [
                    "Define falsifiable checks per candidate.",
                    "Run smallest possible experiment to de-risk main unknown.",
                ]
            ),
            "",
            "# Judgment Criteria",
            "Prefer explicit assumptions and falsifiability over creativity.",
            "",
            "# Context",
            context_value,
        ]
    else:
        spec_parts = [
            "# Role",
            "You are an implementation agent. Do not invent requirements.",
            "",
            "# Spec Version",
            version_hint,
            "",
            "# Objective",
            clean_objective,
            "",
            "# Intent",
            "Implement the objective exactly as specified without inventing requirements.",
            "",
            "# Inputs",
            _bullets(
                [
                    f"Data sources/context: {context_value}",
                    "List formats and update frequency before implementation.",
                ]
            ),
            "",
            "# Outputs",
            _bullets(
                [
                    "List concrete artifacts produced by this implementation.",
                    "Define schemas/contracts for each artifact.",
                ]
            ),
            "",
            "# Constraints",
            constraints_value,
            "",
            "# Invariants",
            _bullets(
                [
                    "Do not violate existing external contracts.",
                    "All behavior must be reproducible and testable.",
                ]
            ),
            "",
            "# Non-Goals",
            _bullets(
                [
                    "Unrelated refactors.",
                    "Speculative feature expansion.",
                ]
            ),
            "",
            "# Edge Cases",
            _bullets(
                [
                    "Known edge cases to handle must be explicit.",
                    "Known edge cases to ignore must be explicit.",
                ]
            ),
            "",
            "# Request",
            "Produce code and tests that satisfy this specification exactly.",
            "",
            "# Judgment Criteria",
            "Any assumption not stated is an error.",
        ]

    spec_text = "\n".join(spec_parts + [""])

    return {
        "spec_text": spec_text,
        "version_hint": version_hint,
        "phase": normalized_phase,
    }


def lint_spec(spec_text: str, phase: str = "execution") -> dict[str, Any]:
    normalized_phase = _normalize_phase(phase)
    checks: list[LintCheck] = []

    sections = _parse_sections(spec_text)
    section_lookup = {name.lower(): body for name, body in sections.items()}
    required_headers = PHASE_HEADERS[normalized_phase]

    for header in required_headers:
        passed = header.lower() in section_lookup
        checks.append(
            LintCheck(
                check=f"required_header:{header}",
                severity="error",
                passed=passed,
                details=f"Missing section header '# {header}'." if not passed else "ok",
            )
        )

    first_header = next(iter(sections), "")
    role_first = first_header.lower() == "role"
    checks.append(
        LintCheck(
            check="role_first_section",
            severity="error",
            passed=role_first,
            details="Role must be the first section." if not role_first else "ok",
        )
    )

    has_min_bullets = spec_text.count("\n- ") >= 8
    checks.append(
        LintCheck(
            check="minimum_bullets",
            severity="warning",
            passed=has_min_bullets,
            details="Include at least 8 bullet points across actionable sections." if not has_min_bullets else "ok",
            )
        )

    intent_present = bool(section_lookup.get("intent", "").strip())
    constraints_present = bool(section_lookup.get("constraints", "").strip())
    judgment_present = bool(section_lookup.get("judgment criteria", "").strip())
    separation_ok = intent_present and constraints_present and judgment_present
    checks.append(
        LintCheck(
            check="intent_constraints_judgment_separation",
            severity="error",
            passed=separation_ok,
            details="Intent, Constraints, and Judgment Criteria sections must all be present and non-empty."
            if not separation_ok
            else "ok",
        )
    )

    failed_checks = [check.as_dict() for check in checks if not check.passed]
    error_failures = [check for check in failed_checks if check["severity"] == "error"]
    warnings = [check for check in failed_checks if check["severity"] == "warning"]

    return {
        "ok": not error_failures,
        "phase": normalized_phase,
        "failed_checks": failed_checks,
        "error_count": len(error_failures),
        "warning_count": len(warnings),
    }
