"""Tests for FileReader class."""

import os
import tempfile
import zipfile
from pathlib import Path
import pytest

from skill_guardian.infrastructure.file_reader import FileReader, FileType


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
def temp_skill_zip(temp_skill_dir):
    """Create a temporary zip file with skill files."""
    zip_path = temp_skill_dir.parent / "test_skill.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        for file_path in temp_skill_dir.rglob("*"):
            if file_path.is_file():
                arcname = file_path.relative_to(temp_skill_dir)
                zf.write(file_path, arcname)

    yield zip_path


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


class TestFileReader:
    """Test suite for FileReader class."""

    def test_detect_file_type(self, temp_skill_md, temp_skill_dir, temp_skill_zip):
        """Test detection of different file types."""
        reader = FileReader()

        # Test markdown file
        assert reader.detect_type(str(temp_skill_md)) == FileType.MARKDOWN

        # Test directory with SKILL.md
        assert reader.detect_type(str(temp_skill_dir)) == FileType.DIRECTORY

        # Test zip file
        assert reader.detect_type(str(temp_skill_zip)) == FileType.ZIP

        # Test batch directory (no SKILL.md)
        with tempfile.TemporaryDirectory() as tmpdir:
            batch_dir = Path(tmpdir)
            assert reader.detect_type(str(batch_dir)) == FileType.BATCH

    def test_read_markdown_skill(self, temp_skill_md):
        """Test reading a single markdown skill file."""
        reader = FileReader()
        result = reader.read_markdown(str(temp_skill_md))

        assert result["name"] == "single_skill"
        assert result["description"] == "A single file skill"
        assert "Single File Skill" in result["body"]
        assert result["scripts"] == []
        assert result["references"] == []
        assert result["assets"] == []

    def test_read_skill_directory(self, temp_skill_dir):
        """Test reading a skill directory with all subdirectories."""
        reader = FileReader()
        result = reader.read_directory(str(temp_skill_dir))

        assert result["name"] == "test_skill"
        assert result["description"] == "A test skill"
        assert "Test Skill" in result["body"]

        # Check scripts
        assert len(result["scripts"]) == 1
        script = result["scripts"][0]
        assert script["path"] == "scripts/main.py"
        assert script["language"] == "python"
        assert "Hello, World!" in script["content"]

        # Check references
        assert len(result["references"]) == 1
        ref = result["references"][0]
        assert ref["path"] == "references/guide.md"
        assert ref["language"] == "markdown"

        # Check assets
        assert len(result["assets"]) == 1
        asset = result["assets"][0]
        assert asset["path"] == "assets/config.json"
        assert asset["language"] == "text"

    def test_read_zip_file(self, temp_skill_zip):
        """Test reading skills from a zip file."""
        reader = FileReader()
        results = reader.read_zip(str(temp_skill_zip))

        assert len(results) == 1
        result = results[0]

        assert result["name"] == "test_skill"
        assert len(result["scripts"]) == 1
        assert result["scripts"][0]["path"] == "scripts/main.py"

    def test_read_batch_directory(self):
        """Test reading multiple skills from a batch directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            batch_dir = Path(tmpdir)

            # Create first skill
            skill1_dir = batch_dir / "skill1"
            skill1_dir.mkdir()
            (skill1_dir / "SKILL.md").write_text(
                "---\nname: skill1\n---\n# Skill 1"
            )

            # Create second skill
            skill2_dir = batch_dir / "skill2"
            skill2_dir.mkdir()
            (skill2_dir / "SKILL.md").write_text(
                "---\nname: skill2\n---\n# Skill 2"
            )

            # Create standalone markdown file
            (batch_dir / "standalone.md").write_text(
                "---\nname: standalone\n---\n# Standalone"
            )

            reader = FileReader()
            results = reader.read_batch(str(batch_dir))

            assert len(results) == 3
            assert any(r["name"] == "skill1" for r in results)
            assert any(r["name"] == "skill2" for r in results)
            assert any(r["name"] == "standalone" for r in results)

    def test_detect_nonexistent_path(self):
        """Test detection of nonexistent path."""
        reader = FileReader()
        with pytest.raises(FileNotFoundError, match="Path not found"):
            reader.detect_type("/nonexistent/path")

    def test_detect_unsupported_file_type(self):
        """Test detection of unsupported file type."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False
        ) as f:
            f.write("Not a valid skill file")
            txt_path = Path(f.name)

        reader = FileReader()
        try:
            with pytest.raises(ValueError, match="Unsupported file type"):
                reader.detect_type(str(txt_path))
        finally:
            txt_path.unlink()

    def test_read_directory_without_skill_md(self):
        """Test reading a directory without SKILL.md."""
        with tempfile.TemporaryDirectory() as tmpdir:
            empty_dir = Path(tmpdir)
            reader = FileReader()

            with pytest.raises(ValueError, match="No SKILL.md found"):
                reader.read_directory(str(empty_dir))

    def test_parse_frontmatter(self):
        """Test frontmatter parsing."""
        reader = FileReader()

        content = (
            "---\n"
            "name: test\n"
            "description: A test skill\n"
            "version: 1.0\n"
            "---\n"
            "# Body content"
        )

        frontmatter, body = reader._parse_frontmatter(content)

        assert frontmatter["name"] == "test"
        assert frontmatter["description"] == "A test skill"
        assert frontmatter["version"] == "1.0"
        assert body == "# Body content"

    def test_parse_frontmatter_no_frontmatter(self):
        """Test parsing markdown without frontmatter."""
        reader = FileReader()

        content = "# Just a heading\n\nSome content."

        frontmatter, body = reader._parse_frontmatter(content)

        assert frontmatter == {}
        assert body == content

    def test_detect_language(self):
        """Test language detection from file extensions."""
        reader = FileReader()

        assert reader._detect_language(Path("test.py")) == "python"
        assert reader._detect_language(Path("test.js")) == "javascript"
        assert reader._detect_language(Path("test.ts")) == "typescript"
        assert reader._detect_language(Path("test.sh")) == "bash"
        assert reader._detect_language(Path("test.bash")) == "bash"
        assert reader._detect_language(Path("test.md")) == "markdown"
        assert reader._detect_language(Path("test.txt")) == "text"
        assert reader._detect_language(Path("test.unknown")) == "text"
