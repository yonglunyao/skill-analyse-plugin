# tests/test_enums.py
import pytest
from skill_guardian.domain.enums import RiskLevel, CheckCategory

def test_risk_level_values():
    assert RiskLevel.Safe.value == 0
    assert RiskLevel.Low.value == 1
    assert RiskLevel.Medium.value == 2
    assert RiskLevel.High.value == 3
    assert RiskLevel.Critical.value == 4

def test_check_category_values():
    assert CheckCategory.PROMPT_INJECTION.value == "prompt_injection"
    assert CheckCategory.COMMAND_EXECUTION.value == "command_execution"

def test_risk_level_from_string():
    assert RiskLevel.from_string("safe") == RiskLevel.Safe
    assert RiskLevel.from_string("critical") == RiskLevel.Critical
