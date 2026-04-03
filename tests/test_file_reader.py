"""Tests for FileReader class."""

import os
import tempfile
import zipfile
from pathlib import Path
import pytest

from skill_guardian.infrastructure.file_reader import FileReader


@pytest.fixture
def temp_skill_dir():
    """Create a temporary directory with skill files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        skill_dir = Path(tmpdir) / "test_skill"
        skill_dir.mkdir()

        # Create skill.md
        (skill_dir / "skill.md").write_text(
            "# Test Skill\n"
            "\n"
            "Description of test skill.\n"
            "\n"
            "## Usage\n"
            "\n"
            "```bash\n"
            "test-skill --help\n"
            "```\n"
        )

        # Create config.json
        (skill_dir / "config.json").write_text('{"name": "test_skill"}')

        # Create subdirectory with additional files
        subdir = skill_dir / "examples"
        subdir.mkdir()
        (subdir / "example1.txt").write_text("Example 1")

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
            "# Single File Skill\n"
            "\n"
            "A skill contained in a single markdown file.\n"
        )
        md_path = Path(f.name)

    yield md_path
    md_path.unlink()


class TestFileReader:
    """Test suite for FileReader class."""

    def test_read_from_markdown_file(self, temp_skill_md):
        """Test reading skill from a single markdown file."""
        reader = FileReader()
        files = reader.read(str(temp_skill_md))

        assert len(files) == 1
        assert "skill.md" in files
        assert "Single File Skill" in files["skill.md"]

    def test_read_from_directory(self, temp_skill_dir):
        """Test reading skill files from a directory."""
        reader = FileReader()
        files = reader.read(str(temp_skill_dir))

        assert len(files) == 3
        assert "skill.md" in files
        assert "config.json" in files
        assert "examples/example1.txt" in files

        # Check content
        assert "Test Skill" in files["skill.md"]
        assert "test_skill" in files["config.json"]
        assert "Example 1" in files["examples/example1.txt"]

    def test_read_from_zip_file(self, temp_skill_zip):
        """Test reading skill files from a zip archive."""
        reader = FileReader()
        files = reader.read(str(temp_skill_zip))

        assert len(files) == 3
        assert "skill.md" in files
        assert "config.json" in files
        assert "examples/example1.txt" in files

    def test_nonexistent_path(self):
        """Test reading from a path that doesn't exist."""
        reader = FileReader()

        with pytest.raises(FileNotFoundError, match="Path not found"):
            reader.read("/nonexistent/path")

    def test_unsupported_file_type(self):
        """Test reading an unsupported file type."""
        with tempfile.NamedTemporaryFile(
            mode="wb", suffix=".txt", delete=False
        ) as f:
            f.write(b"Not a valid skill file")
            txt_path = Path(f.name)

        reader = FileReader()

        with pytest.raises(ValueError, match="Unsupported file type"):
            reader.read(str(txt_path))

        txt_path.unlink()

    def test_empty_directory(self):
        """Test reading from an empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            reader = FileReader()
            files = reader.read(tmpdir)

            assert len(files) == 0

    def test_nested_directory_structure(self):
        """Test reading from a directory with nested structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            skill_dir = Path(tmpdir) / "nested_skill"
            skill_dir.mkdir()

            # Create nested structure
            (skill_dir / "skill.md").write_text("# Nested Skill")
            (skill_dir / "docs" / "guide.md").parent.mkdir(parents=True)
            (skill_dir / "docs" / "guide.md").write_text("# Guide")
            (
                skill_dir / "docs" / "examples" / "example.md"
            ).parent.mkdir(parents=True)
            (
                skill_dir / "docs" / "examples" / "example.md"
            ).write_text("# Example")

            reader = FileReader()
            files = reader.read(str(skill_dir))

            assert len(files) == 3
            assert "skill.md" in files
            assert "docs/guide.md" in files
            assert "docs/examples/example.md" in files
