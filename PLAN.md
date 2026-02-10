# Spec Copilot MCP Plan (v0.1)

## Goal

Build and operate a reliable local MCP server for Codex that enforces spec-first implementation workflow with governance, privacy safety, and support-ready incident handling.

## Facts

1. The stdio MCP server exists with `generate_spec` and `lint_spec`.
2. Spec linting and execution gate CLI are implemented.
3. Governance artifacts exist: style guide, linter checklist, failure taxonomy, postmortem template.
4. Pre-commit automation exists with checkpoint gating and `just` standard/strict modes.
5. Privacy constraints are documented and test-enforced.
6. A throttle incident was captured for support escalation reuse.
7. Test suite is currently passing locally.
8. MCP tools `classify_failure` and `log_incident` are implemented with unit tests and tool contracts.

## Assumptions

1. Primary near-term scope is strengthening and proving the current two-tool MCP workflow before adding more tools.
2. We want spec governance to be mandatory behavior, not optional documentation.
3. CI should eventually enforce the same quality bar as local strict checks.
4. [Speculative] Additional MCP tools (`classify_failure`, `log_incident`) are likely useful after end-to-end workflow proof.

## Decision Log

1. CI strict checks are conditional, not universal.
2. Run strict checks when any combination of these change:
   - files under test (implementation code covered by strict tests)
   - files those implementation files depend on (dependency/config surface)
   - test files themselves
3. Do not run strict for unrelated docs-only or planning-only changes.
4. Execution spec gate blocks on lint errors by default; warnings remain non-blocking.
5. Use warning-fail mode (`--fail-on-warning`) only for high-risk or hardening runs.
6. Complete one more full end-to-end workflow proof before adding new MCP tools (`classify_failure`, `log_incident`).
7. Canonical workflow demo task: implement and maintain `workflow-proof` using `specs/execution/workflow-proof.md`.
8. Use section-by-section interview loops as the primary refinement mechanism for discovery/design drafts.
9. Enforce phase progression in tooling/CI via `spec_copilot.phase_progression` using execution spec stem as task id (single valid revision per phase minimum).

## Milestones

### M1: Operational Baseline Hardening

1. Align local hooks, `just`, docs, and CI on one canonical workflow.
2. Ensure all Python invocation paths are `uv`-managed.
3. Add explicit plan governance references in project docs.

Acceptance criteria:
1. `just precommit-check` and git hook behavior are consistent and deterministic.
2. CI runs and passes current required checks on push/PR, with strict checks triggered by tested-code/dependency/test-file changes.
3. No local-environment identifiers detected by privacy test.

### M2: End-to-End Workflow Proof

1. Add at least one real execution spec in `specs/execution/`.
2. Run the full flow: discovery interview -> design interview -> execution gate -> implement scoped change.
3. Record at least one completed governance cycle using taxonomy + postmortem format (if a failure occurs).

Acceptance criteria:
1. One concrete task is completed using the full spec gate workflow.
2. Evidence is stored in repo artifacts (spec, checkpoint, and if applicable postmortem).
3. Team can repeat the workflow without ad-hoc instructions.

### M3: Capability Expansion (Completed)

1. Decide whether to add MCP tools for failure classification and incident logging.
2. If approved, implement minimal versions with tests and contracts.
3. Integrate outputs into governance docs/checklists.

Acceptance criteria:
1. New tools are callable via MCP and documented.
2. Tests cover success/failure behavior for new tools.
3. Governance docs reflect the expanded workflow.

## Constraints

1. Do not leak local environment identifiers in repository content.
2. Use `uv` as required Python toolchain manager.
3. Use `just` as primary task runner for repeatable project workflows.
4. Preserve progressive spec phases: discovery -> design -> execution.

## Risks

1. CI coverage drift from local strict checks can cause false confidence.
2. Governance artifacts can become stale if not used in real tasks.
3. Spec gate may be bypassed in manual workflows unless reinforced in docs/automation.
4. [Speculative] Tooling overhead could slow iteration if enforcement is expanded too quickly.

## Open Questions

1. No unresolved planning questions at this stage.

## Immediate Next Actions

1. Calibrate failure classification for throttle/rate-limit incidents (for example `429`, `throttle`, `rate limiting`) and add regression tests.
2. Add a documented escalation runbook showing how to collect and submit incident artifacts to Codex support.
3. Define milestone M4 focused on repeated real-world usage feedback and classifier precision.
