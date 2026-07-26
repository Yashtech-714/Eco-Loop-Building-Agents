"""Unit tests for DecisionValidator."""

from src.validator.validator import DecisionValidator


def test_validator_setpoint_clamping():
    """Verify DecisionValidator clamps out-of-bounds setpoint targets."""
    validator = DecisionValidator(min_cooling_c=18.0, max_cooling_c=30.0, max_step_change_c=3.0)

    proposed = {"Thermal Zone 1": 15.0}  # Below min 18°C
    active = {"Thermal Zone 1": 24.0}

    is_valid, cmds, violations = validator.validate_decision(proposed, active)
    assert is_valid is False
    assert len(violations) > 0
    assert cmds[0].cooling_setpoint_c == 18.0  # Clamped to min_cooling_c
