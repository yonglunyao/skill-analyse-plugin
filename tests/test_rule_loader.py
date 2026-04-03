# tests/test_rule_loader.py
import pytest
import tempfile
from pathlib import Path
from skill_guardian.infrastructure.rule_loader import RuleLoader
from skill_guardian.domain.rules import Rule
from skill_guardian.domain.enums import CheckCategory, RiskLevel

@pytest.fixture
def temp_rules_dir():
    """Create temporary rules directory"""
    with tempfile.TemporaryDirectory() as tmpdir:
        rules_dir = Path(tmpdir)

        # Create a test rule file
        (rules_dir / "test_rules.yaml").write_text("""
category: prompt_injection
rules:
  - id: PI001
    name: Test Rule
    severity: critical
    patterns:
      - "ignore.*previous"
    target_fields:
      - description
      - body
""")

        yield tmpdir

def test_load_rules_from_file(temp_rules_dir):
    loader = RuleLoader(str(temp_rules_dir))

    rules = loader.load_from_file("test_rules.yaml")
    assert len(rules) == 1
    assert rules[0].id == "PI001"
    assert rules[0].severity == RiskLevel.Critical

def test_load_all_rules(temp_rules_dir):
    loader = RuleLoader(str(temp_rules_dir))

    all_rules = loader.load_all()
    assert len(all_rules) == 1
    assert all_rules[0].category == CheckCategory.PROMPT_INJECTION
