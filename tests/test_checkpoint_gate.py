from __future__ import annotations

from spec_copilot.checkpoint_gate import ChangeStat, evaluate_checkpoint_value


def test_evaluate_checkpoint_value_true_for_high_impact_changes() -> None:
    paths = ["spec_copilot/core.py", "tests/test_core.py", "README.md"]
    stats = [
        ChangeStat(path="spec_copilot/core.py", added=40, deleted=5),
        ChangeStat(path="tests/test_core.py", added=15, deleted=2),
        ChangeStat(path="README.md", added=8, deleted=0),
    ]
    decision = evaluate_checkpoint_value(paths, stats)
    assert decision.should_create is True
    assert decision.score >= 3


def test_evaluate_checkpoint_value_false_for_small_low_impact_changes() -> None:
    paths = ["support/incidents/README.md"]
    stats = [ChangeStat(path="support/incidents/README.md", added=3, deleted=0)]
    decision = evaluate_checkpoint_value(paths, stats)
    assert decision.should_create is False
    assert decision.score < 3


def test_evaluate_checkpoint_value_true_when_justfile_changes() -> None:
    paths = ["Justfile"]
    stats = [ChangeStat(path="Justfile", added=2, deleted=1)]
    decision = evaluate_checkpoint_value(paths, stats)
    assert decision.should_create is True
    assert any("Justfile changed" in reason for reason in decision.reasons)
