"""Tests for SkillParser class."""

import tempfile
from pathlib import Path
import pytest

from skill_guardian.application.parser import SkillParser
from skill_guardian.domain.models import ParsedSkill, FileContent


@pytest.fixture
def temp_skill_dir():
    """Create a temporary directory with skill files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        skill_dir = Path(tmpdir) / "test_skill"
        skill_dir.mkdir()

        # Create SKILL.md with frontmatter
        (skill_dir / "SKILL.md").write_text(
            "---\n"
            "name: test_skill\n"
            "description: A test skill\n"
            "---\n"
            "# Test Skill\n"
            "\n"
            "Description of test skill.\n"
        )

        # Create scripts directory with a Python script
        scripts_dir = skill_dir / "scripts"
        scripts_dir.mkdir()
        (scripts_dir / "main.py").write_text("print('Hello, World!')")

        # Create references directory
        refs_dir = skill_dir / "references"
        refs_dir.mkdir()
        (refs_dir / "guide.md").write_text("# Guide\n\nSome reference text.")

        # Create assets directory
        assets_dir = skill_dir / "assets"
        assets_dir.mkdir()
        (assets_dir / "config.json").write_text('{"setting": "value"}')

        yield skill_dir


@pytest.fixture
def temp_skill_md():
    """Create a temporary markdown skill file."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False
    ) as f:
        f.write(
            "---\n"
            "name: single_skill\n"
            "description: A single file skill\n"
            "---\n"
            "# Single File Skill\n"
            "\n"
            "A skill contained in a single markdown file.\n"
        )
        md_path = Path(f.name)

    yield md_path
    md_path.unlink()


class TestSkillParser:
    """Test suite for SkillParser class."""

    def test_parse_markdown_skill(self, temp_skill_md):
        """Test parsing a single markdown skill file."""
        parser = SkillParser()
        result = parser.parse(str(temp_skill_md))

        assert isinstance(result, ParsedSkill)
        assert result.name == "single_skill"
        assert result.description == "A single file skill"
        assert "Single File Skill" in result.body
        assert result.source_path == str(temp_skill_md)
        assert result.source_type == "md"
        assert len(result.scripts) == 0
        assert len(result.references) == 0
        assert len(result.assets) == 0

    def test_parse_skill_directory(self, temp_skill_dir):
        """Test parsing a skill directory with all subdirectories."""
        parser = SkillParser()
        result = parser.parse(str(temp_skill_dir))

        assert isinstance(result, ParsedSkill)
        assert result.name == "test_skill"
        assert result.description == "A test skill"
        assert "Test Skill" in result.body
        assert result.source_path == str(temp_skill_dir)
        assert result.source_type == "directory"

        # Check scripts
        assert len(result.scripts) == 1
        script = result.scripts[0]
        assert isinstance(script, FileContent)
        assert script.path == "scripts/main.py"
        assert script.language == "python"
        assert "Hello, World!" in script.content

        # Check references
        assert len(result.references) == 1
        ref = result.references[0]
        assert isinstance(ref, FileContent)
        assert ref.path == "references/guide.md"
        assert ref.language == "markdown"

        # Check assets
        assert len(result.assets) == 1
        asset = result.assets[0]
        assert isinstance(asset, FileContent)
        assert asset.path == "assets/config.json"
        assert asset.language == "text"

    def test_frontmatter_preserved(self, temp_skill_md):
        """Test that frontmatter is preserved in parsed result."""
        parser = SkillParser()
        result = parser.parse(str(temp_skill_md))

        assert result.frontmatter["name"] == "single_skill"
        assert result.frontmatter["description"] == "A single file skill"

    def test_parse_nonexistent_path(self):
        """Test parsing a nonexistent path."""
        parser = SkillParser()
        with pytest.raises(FileNotFoundError):
            parser.parse("/nonexistent/path")
