# mcp/skill_guardian/application/parser.py
from pathlib import Path
from typing import List, Union

from ..infrastructure.file_reader import FileReader, FileType
from ..domain.models import ParsedSkill, FileContent


class SkillParser:
    """Parse skills from various sources into ParsedSkill objects."""

    def __init__(self):
        """Initialize the parser with a file reader."""
        self._reader = FileReader()

    def parse(self, path: str) -> ParsedSkill:
        """
        Parse a skill from the given path.

        Args:
            path: Path to skill file, directory, or zip

        Returns:
            ParsedSkill object containing all skill data

        Raises:
            FileNotFoundError: If path doesn't exist
            ValueError: If path type is unsupported
        """
        file_type = self._reader.detect_type(path)

        if file_type == FileType.MARKDOWN:
            return self._parse_markdown(path)
        elif file_type == FileType.DIRECTORY:
            return self._parse_directory(path)
        elif file_type == FileType.ZIP:
            return self._parse_zip(path)
        else:
            raise ValueError(f"Unsupported file type for parsing: {file_type}")

    def parse_batch(self, path: str) -> List[ParsedSkill]:
        """
        Parse multiple skills from a batch directory.

        Args:
            path: Path to directory containing multiple skills

        Returns:
            List of ParsedSkill objects
        """
        raw_skills = self._reader.read_batch(path)
        return [self._convert_to_parsed_skill(raw, path, "batch") for raw in raw_skills]

    def _parse_markdown(self, path: str) -> ParsedSkill:
        """Parse a single markdown skill file."""
        raw = self._reader.read_markdown(path)
        return self._convert_to_parsed_skill(raw, path, "md")

    def _parse_directory(self, path: str) -> ParsedSkill:
        """Parse a skill directory."""
        raw = self._reader.read_directory(path)
        return self._convert_to_parsed_skill(raw, path, "directory")

    def _parse_zip(self, path: str) -> ParsedSkill:
        """Parse a zip file containing a skill.

        Note: Assumes zip contains a single skill.
        For multiple skills, use parse_batch on extracted directory.
        """
        raw_skills = self._reader.read_zip(path)
        if len(raw_skills) == 0:
            raise ValueError(f"No skills found in zip: {path}")
        if len(raw_skills) > 1:
            raise ValueError(
                f"Zip contains multiple skills. Use parse_batch instead: {path}"
            )
        return self._convert_to_parsed_skill(raw_skills[0], path, "zip")

    def _convert_to_parsed_skill(
        self, raw: dict, source_path: str, source_type: str
    ) -> ParsedSkill:
        """Convert raw file reader output to ParsedSkill model."""
        scripts = [
            FileContent(
                path=s["path"],
                content=s["content"],
                language=s["language"],
            )
            for s in raw.get("scripts", [])
        ]

        references = [
            FileContent(
                path=r["path"],
                content=r["content"],
                language=r["language"],
            )
            for r in raw.get("references", [])
        ]

        assets = [
            FileContent(
                path=a["path"],
                content=a["content"],
                language=a["language"],
            )
            for a in raw.get("assets", [])
        ]

        return ParsedSkill(
            name=raw["name"],
            description=raw["description"],
            frontmatter=raw["frontmatter"],
            body=raw["body"],
            scripts=scripts,
            references=references,
            assets=assets,
            source_path=source_path,
            source_type=source_type,
        )
