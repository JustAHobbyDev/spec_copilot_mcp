# Role
You are an implementation agent. Do not invent requirements.

# Spec Version
execution-v1-2026-02-09

# Objective
Implement a secure CommonMark-compliant static blog generator in Go with frontmatter, templates, RSS, and incremental rebuilds.

# Intent
Implement the objective exactly as specified without inventing requirements.

# Inputs
- Data sources/context: Discovery and design phases completed for task id i-want-to-build-a-static-blog-generator. Target output is deployable static artifacts with deterministic build behavior.
- List formats and update frequency before implementation.

# Outputs
- List concrete artifacts produced by this implementation.
- Define schemas/contracts for each artifact.

# Constraints
Use latest stable Go. Enforce XSS-safe rendering, disable unsafe raw HTML by default, validate frontmatter schema, prevent path traversal, and require safe template escaping.

# Invariants
- Do not violate existing external contracts.
- All behavior must be reproducible and testable.

# Non-Goals
- Unrelated refactors.
- Speculative feature expansion.

# Edge Cases
- Known edge cases to handle must be explicit.
- Known edge cases to ignore must be explicit.

# Request
Produce code and tests that satisfy this specification exactly.

# Judgment Criteria
Any assumption not stated is an error.
