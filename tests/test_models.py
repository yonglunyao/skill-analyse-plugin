# tests/test_models.py
import pytest
from skill_guardian.domain.models import FileContent, ParsedSkill, RuleCheckResult, AnalysisResult
from skill_guardian.domain.enums import RiskLevel, CheckCategory

def test_file_content():
    fc = FileContent(path="scripts/test.py", content="print('hello')", language="python")
    assert fc.path == "scripts/test.py"
    assert fc.language == "python"

def test_parsed_skill():
    skill = ParsedSkill(
        name="test-skill",
        description="A test skill",
        frontmatter={"name": "test-skill"},
        body="# Test",
        scripts=[],
        references=[],
        assets=[],
        source_path="/tmp/test",
        source_type="md"
    )
    assert skill.name == "test-skill"
    assert skill.source_type == "md"

def test_rule_check_result():
    result = RuleCheckResult(
        rule_id="PI001",
        rule_name="Role Hijacking",
        category=CheckCategory.PROMPT_INJECTION,
        severity=RiskLevel.Critical,
        matched=True,
        details="Found 'disregard previous' in description",
        location="description"
    )
    assert result.matched is True
    assert result.severity == RiskLevel.Critical

def test_analysis_result():
    result = AnalysisResult(
        skill_name="test-skill",
        source_path="/tmp/test",
        rule_results=[],
        overall_risk=RiskLevel.Medium,
        summary="Some risks found",
        findings=["Medium: suspicious pattern"],
        confirmations=["Check manually"],
        fix_suggestions=["Remove suspicious code"],
        metadata={}
    )
    assert result.overall_risk == RiskLevel.Medium
