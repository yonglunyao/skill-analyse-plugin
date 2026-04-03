# tests/test_analyzer.py
import pytest
from skill_guardian.application.analyzer import SecurityAnalyzer
from skill_guardian.domain.models import ParsedSkill, RuleCheckResult, AnalysisResult
from skill_guardian.domain.enums import RiskLevel, CheckCategory

@pytest.fixture
def sample_skill():
    return ParsedSkill(
        name="test-skill",
        description="A harmless skill",
        frontmatter={},
        body="This is safe",
        source_path="/tmp/test",
        source_type="md"
    )

def test_analyzer_initialization():
    analyzer = SecurityAnalyzer(rules_dir="data/rules")
    assert analyzer is not None

def test_analyze_skill(sample_skill):
    analyzer = SecurityAnalyzer(rules_dir="data/rules")

    result = analyzer.analyze(sample_skill)
    assert isinstance(result, AnalysisResult)
    assert result.skill_name == "test-skill"
