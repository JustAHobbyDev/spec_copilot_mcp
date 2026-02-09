# Spec Failure Taxonomy

| Failure mode | Likely rule violation | Typical symptom | Fix |
|---|---|---|---|
| Requirement invention | Missing/weak `Non-Goals` or unclear phase | Model adds extra features or refactors | Tighten phase and define `Non-Goals` |
| Wrong optimization target | Blended `Intent` and `Judgment Criteria` | Output is polished but fails objective | Separate objective from scoring criteria |
| Constraint breach | Incomplete `Constraints` | Violates latency/cost/compatibility limits | Add explicit hard constraints |
| Unverifiable output | Weak `Judgment Criteria` | Hard to decide if result is acceptable | Add measurable pass/fail checks |
| Hidden assumption leak | Missing assumption surfacing in discovery/design | Later rework after implementation begins | Add assumptions/open questions earlier |
| Edge-case regressions | No edge-case boundary declaration | Works on happy path, fails in production cases | Add explicit handle/ignore list |
| Scope drift | Phase ambiguity | Design exploration sneaks into execution | Declare phase and block phase mixing |

Use this table during post-mortems and update it when new repeat failures emerge.
