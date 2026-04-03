# tests/test_rule_loader.py
import pytest
import tempfile
import shutil
from pathlib import Path

from skill_guardian.infrastructure.rule_loader import RuleLoader
from skill_guardian.domain.rules import Rule
from skill_guardian.domain.enums import CheckCategory, RiskLevel


class TestRuleLoader:
    """Test RuleLoader functionality"""

    @pytest.fixture
    def temp_rules_dir(self):
        """Create temporary directory for test rules"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)

    @pytest.fixture
    def sample_rule_file(self, temp_rules_dir):
        """Create sample rule file"""
        rule_content = """
category: command_injection
rules:
  - id: CMD-001
    name: Direct Command Execution
    severity: critical
    patterns:
      - "os.system"
      - "subprocess.call"
    target_fields:
      - "code"
    description: "Detect direct command execution"
  - id: CMD-002
    name: Shell Command in String
    severity: high
    patterns:
      - "eval"
      - "exec"
    target_fields:
      - "code"
      - "description"
    description: "Detect dynamic code execution"
"""
        rule_file = Path(temp_rules_dir) / "test_rules.yaml"
        rule_file.write_text(rule_content)
        return "test_rules.yaml"

    def test_load_from_file(self, temp_rules_dir, sample_rule_file):
        """Test loading rules from single file"""
        loader = RuleLoader(temp_rules_dir)
        rules = loader.load_from_file(sample_rule_file)

        assert len(rules) == 2
        assert rules[0].id == "CMD-001"
        assert rules[0].name == "Direct Command Execution"
        assert rules[0].category == CheckCategory.COMMAND_INJECTION
        assert rules[0].severity == RiskLevel.Critical
        assert "os.system" in rules[0].patterns

    def test_load_nonexistent_file(self, temp_rules_dir):
        """Test loading non-existent file raises error"""
        loader = RuleLoader(temp_rules_dir)

        with pytest.raises(FileNotFoundError):
            loader.load_from_file("nonexistent.yaml")

    def test_load_all(self, temp_rules_dir, sample_rule_file):
        """Test loading all rules from directory"""
        # Create second rule file
        rule_content2 = """
category: path_traversal
rules:
  - id: PATH-001
    name: Path Traversal Pattern
    severity: high
    patterns:
      - "../"
      - "..\\\\"
    target_fields:
      - "path"
    description: "Detect path traversal patterns"
"""
        rule_file2 = Path(temp_rules_dir) / "path_rules.yaml"
        rule_file2.write_text(rule_content2)

        loader = RuleLoader(temp_rules_dir)
        rules = loader.load_all()

        assert len(rules) == 3
        rule_ids = [r.id for r in rules]
        assert "CMD-001" in rule_ids
        assert "CMD-002" in rule_ids
        assert "PATH-001" in rule_ids

    def test_parse_rule_category(self, temp_rules_dir):
        """Test category parsing"""
        rule_content = """
category: sql_injection
rules:
  - id: SQL-001
    name: SQL Injection Pattern
    severity: critical
    patterns:
      - "SELECT.*WHERE"
    target_fields:
      - "query"
    description: "Detect SQL patterns"
"""
        rule_file = Path(temp_rules_dir) / "sql_rules.yaml"
        rule_file.write_text(rule_content)

        loader = RuleLoader(temp_rules_dir)
        rules = loader.load_from_file("sql_rules.yaml")

        assert rules[0].category == CheckCategory.SQL_INJECTION

    def test_parse_rule_severity(self, temp_rules_dir):
        """Test severity parsing"""
        rule_content = """
category: command_injection
rules:
  - id: CMD-003
    name: Low Risk Command
    severity: low
    patterns:
      - "print"
    target_fields:
      - "code"
    description: "Low risk pattern"
"""
        rule_file = Path(temp_rules_dir) / "low_rules.yaml"
        rule_file.write_text(rule_content)

        loader = RuleLoader(temp_rules_dir)
        rules = loader.load_from_file("low_rules.yaml")

        assert rules[0].severity == RiskLevel.Low
