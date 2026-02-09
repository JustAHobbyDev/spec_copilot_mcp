# Agent Constraints

## Privacy And Portability

- Never include local environment identifiers in repository content.
- Forbidden in docs, specs, checkpoints, and examples:
  - absolute user-specific paths in local home directories
  - machine-specific home shortcuts tied to local tooling
  - real local usernames or workstation-identifying strings
- Use placeholders instead:
  - `<repo-root>`
  - `<codex-home>`
  - `<user-home>`

## Enforcement

- Treat any detected local-environment identifier as a blocking issue.
- Fix the source content before proceeding with other changes.
