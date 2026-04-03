# tests/test_reporter.py
import pytest
import tempfile
import os
from pathlib import Path
from skill_guardian.application.reporter import ReportGenerator
from skill_guardian.domain.models import AnalysisResult
from skill_guardian.domain.enums import RiskLevel

@pytest.fixture
def sample_result():
    return AnalysisResult(
        skill_name="test-skill",
        source_path="/tmp/test",
        overall_risk=RiskLevel.Medium,
        summary="Some issues found",
        findings=["Medium: Test issue"],
        confirmations=["Check manually"],
        fix_suggestions=["Fix the issue"],
        metadata={"has_scripts": False}
    )

def test_generate_markdown_report(sample_result):
    reporter = ReportGenerator()

    md = reporter.generate_markdown([sample_result])
    assert "# Skill Guardian Security Report" in md
    assert "test-skill" in md
    assert "Medium" in md

def test_generate_csv_report(sample_result):
    reporter = ReportGenerator()

    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = reporter.generate_csv([sample_result], tmpdir)

        assert os.path.exists(output_path)
        with open(output_path, "r") as f:
            content = f.read()
            assert "skill_name" in content
            assert "test-skill" in content
