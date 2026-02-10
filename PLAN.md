# Spec Copilot MCP Plan (v0.1)

## Goal

Build and operate a reliable local MCP server for Codex that enforces spec-first implementation workflow with governance, privacy safety, and support-ready incident handling.

## Facts

1. The stdio MCP server now provides spec generation, linting, failure handling, and interview workflow tools.
2. Progressive phase model currently includes `discovery`, `alignment`, `design`, and `execution`.
3. Spec linting, execution gate CLI, and phase progression checks are implemented.
4. Governance artifacts exist: style guide, linter checklist, failure taxonomy, and postmortem template.
5. Pre-commit automation exists with checkpoint gating and `just` standard/strict modes.
6. Privacy constraints are documented and test-enforced.
7. Incident capture is implemented (`log_incident`) with support-ready markdown artifacts.
8. The test suite is currently passing locally.
9. External consumer-project proof has been executed successfully (interview flow and phase promotions with persisted artifacts).
10. Throttle/rate-limit classification calibration is implemented with regression tests.
11. Support escalation runbook and consumer-proof summary artifacts are documented in-repo.
12. First M5 adoption feedback entry has been recorded for `kalshi-15m-btc-pipeline`.
13. Session artifacts currently persist under consumer project `specs/_sessions/` and can create unwanted VCS noise.

## Assumptions

1. Primary near-term scope is hardening and operationalizing the interview-driven MCP workflow for external projects.
2. Spec governance should remain mandatory behavior, not optional documentation.
3. CI should continue enforcing parity with local strict checks.
4. [Speculative] Classification precision and support escalation ergonomics will need iterative tuning with real incidents.
5. [Speculative] Most consumer projects do not want interview session state tracked in git by default.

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
10. Interview MCP workflow is first-class with session persistence and lint-gated phase promotion.
11. `alignment` is a supported intermediate phase between discovery and design.
12. Repository scope remains spec-tooling for other projects; product implementation is out of scope.
13. Session artifacts should be treated as runtime state, not source artifacts.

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
2. Run the full flow: discovery/alignment/design interview -> execution readiness.
3. Record at least one completed governance cycle using taxonomy + postmortem format (if a failure occurs).

Acceptance criteria:
1. One concrete task is completed using the full spec gate workflow.
2. Evidence is stored in repo artifacts (spec, checkpoint, and if applicable postmortem).
3. Team can repeat the workflow without ad-hoc instructions.

Status:
1. Completed.

### M3: Capability Expansion (Completed)

1. Decide whether to add MCP tools for failure classification and incident logging.
2. If approved, implement minimal versions with tests and contracts.
3. Integrate outputs into governance docs/checklists.

Acceptance criteria:
1. New tools are callable via MCP and documented.
2. Tests cover success/failure behavior for new tools.
3. Governance docs reflect the expanded workflow.

Status:
1. Completed.

### M4: Consumer Workflow Hardening

1. Prove end-to-end interview workflow from an external consumer project root. (Completed)
2. Calibrate failure classification for throttle/rate-limit incidents and add regression tests. (Completed)
3. Add a support escalation runbook for Codex support handoff. (Completed)
4. Add a checked-in consumer workflow proof summary artifact. (Completed)

Acceptance criteria:
1. External root proof artifacts exist for session + phase revisions.
2. Throttle incidents classify consistently with explicit test coverage.
3. Support handoff path is documented and reproducible.

Status:
1. Completed.

### M5: Baseline Release and Adoption

1. Cut a stable baseline tag for downstream consumers.
2. Maintain operator workflow with incident runbook and anomaly policy.
3. Collect first wave of external project feedback for interview contract refinement.
4. Use `kalshi-15m-btc-pipeline` as the canonical external workflow proof target.
5. Keep MCP schema changes additive-only throughout `v1.0.x`.
6. Eliminate default git-noise from session artifacts while preserving resumable interviews.

Acceptance criteria:
1. Baseline tag exists and references a passing commit.
2. Incident handling path remains documented and repeatable.
3. At least one follow-up improvement candidate is recorded from real usage.
4. Canonical proof target runs are logged with outcomes and friction points.
5. Session state persistence is reliable without requiring consumers to track session artifacts in git.

Status:
1. In progress (first canonical target run recorded; transport stability friction under analysis).

### M5 Task: Session Artifact Hygiene

Objective:
1. Prevent default session persistence from polluting consumer repositories while keeping interview resume capability.

Resolved questions:
1. Should session artifacts be committed by default?
   - Answer: No.
2. Should spec revisions remain in-project?
   - Answer: Yes, keep `specs/<phase>/<task-id>/vN.md` as project artifacts.
3. Where should session runtime state live by default?
   - Answer: External writable state directory under `<codex-home>` (or explicit override), not consumer `specs/`.
4. Should in-project session persistence still be possible?
   - Answer: Yes, opt-in via explicit configuration.
5. Do we need additive-only contract constraints for this change?
   - Answer: Yes. Any behavior change must keep existing MCP response fields additive-compatible in `v1.0.x`.
6. Should we use a mirror index for fast cross-project resume by `session_id`?
   - Answer: Yes.

Implementation tasks:
1. Add configurable session-state root with safe default outside consumer repo.
2. Add migration behavior for existing sessions (read old location if present, write new default location).
3. Document recommended consumer `.gitignore` entries for `specs/_sessions/` and runtime artifact directories.
4. Add tests covering default location, opt-in in-project mode, and resume behavior across locations.
5. Add interview progress visibility API/tooling that returns a checklist tree shaped as `spec type -> sections` with completion status and current active section.
6. Update interview flow behavior at end-of-section:
   - after the last required section answer, prompt user to `lint` or `skip lint`
   - if lint succeeds, or if user skips lint, prompt user to proceed to next phase only when a next phase exists
   - if no next phase exists, explicitly inform the user the interview workflow is complete

Mirror index implementation details (for execution phase):
1. Default storage root:
   - `<codex-home>/state/spec-copilot/`
2. Session file layout:
   - `sessions/<project-fingerprint>/<session-id>.json`
3. Mirror index file:
   - `session-index.json` at `<codex-home>/state/spec-copilot/`
4. Naming:
   - `project-fingerprint = <project-slug>-<hash8>`
   - `session-id` stays UUID.
5. Index contract:
   - map `session_id -> absolute session file path`
   - include `project_root` and `updated_at` metadata for diagnostics.
6. Lookup/write policy:
   - read: index first, then fallback to legacy search (`specs/_sessions`) if not found.
   - write: always write to configured root and upsert index.
7. Stale-entry handling:
   - if indexed path missing, remove stale entry and continue fallback search.
   - heal index on successful fallback resolution.
8. Migration:
   - do not hard-migrate files immediately.
   - support lazy migration: first successful read of legacy file rewrites to new root and updates index.
9. Opt-in in-project mode:
   - allow explicit config to store sessions in project-local path when desired.
10. Compatibility:
   - keep MCP response fields additive-only in `v1.0.x`.
   - no breaking change to existing required inputs/outputs.

Open questions (resolved for execution):
1. Index location?
   - Resolved: `<codex-home>/state/spec-copilot/session-index.json`.
2. Should missing index block resume?
   - Resolved: No, fallback search path remains.
3. Should legacy `specs/_sessions` be supported temporarily?
   - Resolved: Yes, with lazy migration and eventual deprecation note in docs.

## Constraints

1. Do not leak local environment identifiers in repository content.
2. Use `uv` as required Python toolchain manager.
3. Use `just` as primary task runner for repeatable project workflows.
4. Preserve progressive spec phases: discovery -> alignment -> design -> execution.
5. Repository output should prioritize spec generation workflows for other projects.

## Risks

1. CI coverage drift from local strict checks can cause false confidence.
2. Governance artifacts can become stale if not used in real tasks.
3. Spec gate may be bypassed in manual workflows unless reinforced in docs/automation.
4. [Speculative] Tooling overhead could slow iteration if enforcement is expanded too quickly.
5. [Speculative] Interview state persistence across heterogeneous project roots may expose edge cases.

## Open Questions

1. No unresolved planning questions at this stage.

## Immediate Next Actions

1. Deep-dive intermittent MCP `Transport closed` friction from canonical target runs and isolate failure boundaries.
2. Add a brief operator troubleshooting section to reduce recovery time when bridge instability appears.
3. Implement M5 session-artifact hygiene task (external default state location + docs + tests).
4. Define and implement interview progress checklist output (`spec type -> sections`) for on-demand status visibility.
5. Implement end-of-section decision prompts (`lint` vs `skip lint`, then conditional next-phase prompt).
