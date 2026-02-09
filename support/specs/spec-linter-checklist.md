# Spec Linter Checklist (Pre-Flight)

Run this before any `execution` implementation request.

1. Phase declared and correct (`discovery`, `design`, or `execution`).
2. `Intent` is concrete and testable.
3. `Constraints` include hard boundaries (performance, cost, compatibility, risk).
4. `Judgment Criteria` define pass/fail outcomes.
5. `Invariants` are explicit and non-negotiable.
6. `Non-Goals` are explicit to prevent scope creep.
7. Edge-case handling boundaries are declared (handle vs ignore).

If any item fails, revise the spec before running implementation.
