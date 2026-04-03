# tests/test_parser.py
import pytest
import tempfile
from pathlib import Path
from skill_guardian.application.parser import SkillParser
from skill_guardian.domain.models import ParsedSkill

@pytest.fixture
def temp_input():
    """Create temporary input for testing"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a skill directory
        skill_dir = Path(tmpdir) / "test-skill"
        skill_dir.mkdir()

        (skill_dir / "SKILL.md").write_text("""---
name: test-skill
description: A test skill
---
# Test
""")

        yield tmpdir

def test_parse_single_markdown(temp_input):
    parser = SkillParser()
    skill_md = Path(temp_input) / "test-skill" / "SKILL.md"

    results = parser.parse(str(skill_md))
    assert len(results) == 1
    assert results[0].name == "test-skill"
    assert isinstance(results[0], ParsedSkill)

def test_parse_directory(temp_input):
    parser = SkillParser()
    skill_dir = Path(temp_input) / "test-skill"

    results = parser.parse(str(skill_dir))
    assert len(results) == 1
    assert results[0].source_type == "directory"
