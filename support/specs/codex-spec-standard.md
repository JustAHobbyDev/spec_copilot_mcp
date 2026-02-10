# Codex Spec Standard

## Purpose

A progressive specification model for Codex/ChatGPT collaboration:

1. Explore without premature rigidity.
2. Converge with explicit tradeoffs.
3. Execute with strict, testable requirements.

## Core Rule

Every spec must separate:

- Intent
- Constraints
- Judgment Criteria

## Phases

### Discovery

Use when problem understanding is still incomplete.

- Required focus:
  - surface assumptions
  - identify unknowns
  - generate alternative approaches

### Design

Use when narrowing options and validating direction.

- Required focus:
  - accepted/rejected decisions
  - tradeoffs between candidate designs
  - falsifiable validation plan

### Execution

Use when implementation starts.

- Required focus:
  - explicit inputs/outputs/contracts
  - invariants and non-goals
  - edge-case handling boundaries
  - no unstated assumptions

## Linting Policy

A valid spec must:

- include phase-required headers
- keep `Role` as first section
- include non-empty `Intent`, `Constraints`, and `Judgment Criteria`
- provide actionable bullets (warning if too sparse)

## Review Loop

Periodically run meta-analysis on recent specs:

- ambiguity
- hidden assumptions
- overconstraint vs underconstraint
- model overreach patterns

Then update this standard and templates.

## Companion Docs

- Primary one-page control document: `support/specs/spec-style-guide.md`
- Pre-flight execution gate: `support/specs/spec-linter-checklist.md`
- Post-mortem mapping: `support/specs/failure-taxonomy.md`
- Postmortem template: `support/specs/postmortem-template.md`
