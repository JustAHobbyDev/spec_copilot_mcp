from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import re
from typing import Any

TAXONOMY = {
    "A": "Requirement invention",
    "B": "Wrong optimization target",
    "C": "Constraint breach",
    "D": "Unverifiable output",
    "E": "Hidden assumption leak",
    "F": "Edge-case regressions",
    "G": "Scope drift",
}


@dataclass(frozen=True)
class Classification:
    category: str
    label: str
    confidence: float
    rationale: str
    matched_signals: list[str]

    def as_dict(self) -> dict[str, Any]:
        return {
            "category": self.category,
            "label": self.label,
            "confidence": round(self.confidence, 2),
            "rationale": self.rationale,
            "matched_signals": self.matched_signals,
        }


def classify_failure(
    *,
    observed_failure: str,
    violated_checks: list[str] | None = None,
    spec_excerpt: str = "",
) -> dict[str, Any]:
    text = " ".join(
        [
            observed_failure or "",
            " ".join(violated_checks or []),
            spec_excerpt or "",
        ]
    ).lower()
    text = re.sub(r"\s+", " ", text).strip()
    classification = _classify_text(text)
    return classification.as_dict()


def _classify_text(text: str) -> Classification:
    if not text:
        return Classification(
            category="D",
            label=TAXONOMY["D"],
            confidence=0.3,
            rationale="No failure details supplied; defaulting to unverifiable output.",
            matched_signals=["no-input"],
        )

    rules: list[tuple[str, list[str], float]] = [
        ("A", ["invent", "extra feature", "out of scope", "unrelated refactor"], 0.82),
        ("B", ["wrong target", "optimized", "polished but", "not objective"], 0.72),
        (
            "C",
            [
                "constraint",
                "latency",
                "cost",
                "compatibility",
                "security violation",
                "429",
                "too many requests",
                "throttle",
                "throttling",
                "rate limit",
                "rate limiting",
                "retry limit",
            ],
            0.85,
        ),
        ("D", ["unclear", "cannot verify", "not testable", "ambiguous acceptance"], 0.78),
        ("E", ["assumption", "unknown", "not surfaced", "leakage"], 0.7),
        ("F", ["edge case", "happy path", "regression", "boundary"], 0.84),
        ("G", ["phase drift", "scope drift", "mixing phases", "execution design"], 0.8),
    ]

    best: tuple[str, list[str], float] | None = None
    best_hits = 0
    best_signals: list[str] = []
    for category, signals, base_conf in rules:
        hits = [signal for signal in signals if signal in text]
        if len(hits) > best_hits:
            best = (category, hits, base_conf)
            best_hits = len(hits)
            best_signals = hits

    if best is None:
        return Classification(
            category="D",
            label=TAXONOMY["D"],
            confidence=0.45,
            rationale="No taxonomy-specific keywords found; mapping to unverifiable output as default.",
            matched_signals=["fallback-default"],
        )

    category, hits, base_conf = best
    confidence = min(0.95, base_conf + (0.04 * (len(hits) - 1)))
    return Classification(
        category=category,
        label=TAXONOMY[category],
        confidence=confidence,
        rationale=f"Matched signals suggesting category {category}.",
        matched_signals=best_signals,
    )


def log_incident(
    *,
    title: str,
    observed_error: str,
    request_id: str = "",
    timestamp_utc: str = "",
    diagnosis: str = "",
    model: str = "",
    workspace: str = "<repo-root>",
    additional_notes: list[str] | None = None,
    incident_dir: str = "support/incidents",
) -> dict[str, Any]:
    cleaned_title = (title or "").strip()
    if not cleaned_title:
        raise ValueError("title must be non-empty")
    cleaned_error = (observed_error or "").strip()
    if not cleaned_error:
        raise ValueError("observed_error must be non-empty")

    ts = _normalize_timestamp(timestamp_utc)
    slug = _slugify(cleaned_title)
    filename = f"{ts[:10]}-{slug}.md"
    root = Path.cwd()
    out_dir = root / incident_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / filename

    category = classify_failure(
        observed_failure=f"{cleaned_title}. {cleaned_error}. {diagnosis}",
        violated_checks=[],
        spec_excerpt="",
    )

    note_lines = additional_notes or []
    notes_block = "\n".join(f"- {line}" for line in note_lines) if note_lines else "- "
    diagnosis_line = diagnosis.strip() or "Pending deeper diagnosis."
    req_id_line = request_id.strip() or "<request-id>"
    model_line = model.strip() or "<model>"

    content = "\n".join(
        [
            f"# {cleaned_title} ({ts[:10]})",
            "",
            "## Summary",
            "",
            f"- Incident type: {category['label']} ({category['category']})",
            f"- User-visible error: `{cleaned_error}`",
            "- Status: open",
            f"- Date recorded: {ts[:10]}",
            "",
            "## Identifying Data",
            "",
            f"- Request ID: `{req_id_line}`",
            f"- First observed timestamp (UTC): `{ts}`",
            f"- Model: `{model_line}`",
            f"- Workspace: `{workspace}`",
            "",
            "## Diagnosis",
            "",
            f"- Primary diagnosis: {diagnosis_line}",
            f"- Taxonomy category: `{category['category']}` ({category['label']})",
            f"- Classification confidence: `{category['confidence']}`",
            f"- Matched signals: {', '.join(category['matched_signals'])}",
            "",
            "## Notes",
            "",
            notes_block,
            "",
            "## Support Escalation Snippet",
            "",
            "```text",
            f"Subject: {cleaned_title}",
            "",
            "Observed error:",
            cleaned_error,
            "",
            "Request ID:",
            req_id_line,
            "",
            "Timestamp (UTC):",
            ts,
            "",
            "Model:",
            model_line,
            "",
            "Workspace:",
            workspace,
            "",
            "Diagnosis:",
            diagnosis_line,
            "```",
            "",
        ]
    )
    out_path.write_text(content, encoding="utf-8")
    return {
        "ok": True,
        "incident_path": str(out_path),
        "category": category["category"],
        "label": category["label"],
        "timestamp_utc": ts,
    }


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "incident"


def _normalize_timestamp(value: str) -> str:
    if value.strip():
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            dt = datetime.now(timezone.utc)
    else:
        dt = datetime.now(timezone.utc)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
