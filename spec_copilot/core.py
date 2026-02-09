from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

PHASE_GUIDANCE = {
    "discovery": "Clarify unknowns, map constraints, and identify viable approaches.",
    "design": "Define architecture, interfaces, and implementation boundaries.",
    "execution": "Translate plan into concrete implementation and validation steps.",
}

REQUIRED_HEADERS = [
    "Objective",
    "Phase",
    "Context",
    "Constraints",
    "Assumptions",
    "Scope",
    "Implementation Plan",
    "Validation Plan",
    "Acceptance Criteria",
    "Risks",
]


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

    assumptions = [
        "Inputs and dependencies are available at implementation time.",
        "Changes should preserve existing behavior unless explicitly requested.",
        "Validation can be automated with tests or deterministic checks.",
    ]
    scope = [
        "In scope: the minimum implementation required to satisfy the objective.",
        "Out of scope: unrelated refactors and speculative platform changes.",
    ]
    plan = [
        "Break down work into discrete, reviewable implementation steps.",
        "Implement changes with clear file-level ownership.",
        "Validate with tests and/or executable checks before finalizing.",
    ]
    validation = [
        "Run automated tests that cover core and edge behavior.",
        "Verify acceptance criteria directly against produced outputs.",
        "Document residual risks and follow-up actions.",
    ]
    criteria = [
        "All required functionality from the objective is implemented.",
        "No error-level lint checks remain in the spec.",
        "Validation evidence is available and reproducible.",
    ]
    risks = [
        "Ambiguity in objective wording may cause scope drift.",
        "Hidden dependency constraints may block implementation details.",
        "Insufficient test coverage may miss regressions.",
    ]

    def _bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items)

    spec_text = "\n".join(
        [
            "# Objective",
            clean_objective,
            "",
            "# Phase",
            f"{normalized_phase}: {PHASE_GUIDANCE[normalized_phase]}",
            "",
            "# Context",
            context_value,
            "",
            "# Constraints",
            constraints_value,
            "",
            "# Assumptions",
            _bullets(assumptions),
            "",
            "# Scope",
            _bullets(scope),
            "",
            "# Implementation Plan",
            _bullets(plan),
            "",
            "# Validation Plan",
            _bullets(validation),
            "",
            "# Acceptance Criteria",
            _bullets(criteria),
            "",
            "# Risks",
            _bullets(risks),
            "",
        ]
    )

    return {
        "spec_text": spec_text,
        "version_hint": version_hint,
        "phase": normalized_phase,
    }


def lint_spec(spec_text: str, phase: str = "execution") -> dict[str, Any]:
    normalized_phase = _normalize_phase(phase)
    checks: list[LintCheck] = []

    lines = _non_empty_lines(spec_text)
    joined_lower = "\n".join(lines).lower()

    for header in REQUIRED_HEADERS:
        header_token = f"# {header}".lower()
        passed = header_token in joined_lower
        checks.append(
            LintCheck(
                check=f"required_header:{header}",
                severity="error",
                passed=passed,
                details=f"Missing section header '# {header}'." if not passed else "ok",
            )
        )

    objective_present = bool(lines and lines[0].lower() == "# objective")
    checks.append(
        LintCheck(
            check="objective_first_section",
            severity="error",
            passed=objective_present,
            details="Objective must be the first section." if not objective_present else "ok",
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

    mentions_phase = normalized_phase in joined_lower
    checks.append(
        LintCheck(
            check="phase_mentioned",
            severity="warning",
            passed=mentions_phase,
            details=f"Spec should explicitly mention phase '{normalized_phase}'." if not mentions_phase else "ok",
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
