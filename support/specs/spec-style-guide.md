# Spec Copilot Spec Style Guide (One Page)

## Purpose

This guide is mandatory for all non-trivial Codex/ChatGPT work in this project.

## Core Contract

Every spec must explicitly separate:

- `Intent`: what we are trying to achieve
- `Constraints`: what must not be violated
- `Judgment Criteria`: how success is evaluated

If any of these are missing or vague, the spec is not execution-ready.

## Phase Discipline

Every task must be classified as exactly one phase before prompting:

- `discovery`: explore options and unknowns
- `design`: converge on testable design choices
- `execution`: implement a fixed spec without inventing requirements

If phase is unclear, stop and resolve phase first.

## Enforcement Rules

1. `Role` must be the first section.
2. `Intent`, `Constraints`, and `Judgment Criteria` must be present and non-empty.
3. For `execution` specs, silence means prohibition:
   - unstated assumptions are errors
   - out-of-scope work is blocked unless promoted into the spec
4. `Non-Goals` and `Invariants` must be explicit for `execution`.
5. Ambiguous language (`maybe`, `probably`, `should be fine`) is banned in `execution`.
6. Local-environment identifiers are prohibited in repository artifacts.
   - Do not include user-specific absolute paths, local usernames, or local tool home shortcuts.
   - Use `<repo-root>`, `<codex-home>`, and `<user-home>` placeholders.

## Prompting Behavior Rules

1. Treat violations as process defects, not just bad model output.
2. When output overreaches, identify the violated rule and patch the spec.
3. Prefer falsifiable criteria over stylistic preferences.
4. Keep specs concise but complete enough to prevent requirement invention.

## Incident Response Loop

When output quality fails, follow this sequence:

1. Classify the failure using `support/specs/failure-taxonomy.md` (`A` through `G`).
2. Identify violated linter checks and missing/weak spec rules.
3. Update the relevant artifact (`spec`, `linter`, `style guide`, or `taxonomy`).
4. Record the event with `support/specs/postmortem-template.md`.
5. Re-run gates and tests before retrying implementation.

Do not use blind retries as a corrective strategy.

## Codex-Specific Guidance

Codex quality improves when the spec states:

- explicit `Non-Goals`
- explicit `Invariants`
- exact acceptance criteria

This project treats these as required execution controls.

## Review Cadence

Periodically perform meta-review across recent specs for:

- ambiguity
- hidden assumptions
- overconstraint vs underconstraint
- repeated model overreach

Update this guide when repeat failures expose missing rules.
