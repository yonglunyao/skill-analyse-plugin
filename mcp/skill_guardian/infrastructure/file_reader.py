# mcp/skill_guardian/infrastructure/file_reader.py
import os
import zipfile
import tempfile
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional
from enum import Enum
import re

class FileType(Enum):
    """Input file types"""
    MARKDOWN = "md"
    DIRECTORY = "directory"
    ZIP = "zip"
    BATCH = "batch"

class FileReader:
    """Read skills from various sources"""

    def detect_type(self, path: str) -> FileType:
        """Detect the type of input"""
        path_obj = Path(path)

        if not path_obj.exists():
            raise FileNotFoundError(f"Path not found: {path}")

        if path_obj.is_file():
            if path_obj.suffix == ".zip":
                return FileType.ZIP
            elif path_obj.suffix in [".md", ".markdown"]:
                return FileType.MARKDOWN
            else:
                raise ValueError(f"Unsupported file type: {path_obj.suffix}")

        if path_obj.is_dir():
            # Check if it's a single skill directory (has SKILL.md)
            if (path_obj / "SKILL.md").exists():
                return FileType.DIRECTORY
            else:
                return FileType.BATCH

        raise ValueError(f"Cannot determine type for: {path}")

    def read_markdown(self, path: str) -> Dict[str, Any]:
        """Read a single SKILL.md file"""
        path_obj = Path(path)

        with open(path_obj, "r", encoding="utf-8") as f:
            content = f.read()

        # Parse frontmatter
        frontmatter, body = self._parse_frontmatter(content)

        return {
            "frontmatter": frontmatter,
            "body": body,
            "name": frontmatter.get("name", path_obj.stem),
            "description": frontmatter.get("description", ""),
            "scripts": [],
            "references": [],
            "assets": [],
        }

    def read_directory(self, path: str) -> Dict[str, Any]:
        """Read a skill directory"""
        path_obj = Path(path)

        # Read main SKILL.md
        skill_md = path_obj / "SKILL.md"
        if not skill_md.exists():
            raise ValueError(f"No SKILL.md found in: {path}")

        result = self.read_markdown(str(skill_md))

        # Read scripts
        scripts_dir = path_obj / "scripts"
        if scripts_dir.exists():
            result["scripts"] = self._read_directory_files(scripts_dir, "scripts")

        # Read references
        refs_dir = path_obj / "references"
        if refs_dir.exists():
            result["references"] = self._read_directory_files(refs_dir, "references")

        # Read assets
        assets_dir = path_obj / "assets"
        if assets_dir.exists():
            result["assets"] = self._read_directory_files(assets_dir, "assets")

        return result

    def read_zip(self, path: str) -> List[Dict[str, Any]]:
        """Read skills from a zip file"""
        results = []
        temp_dir = None

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                temp_dir = tmpdir

                with zipfile.ZipFile(path, "r") as zf:
                    zf.extractall(tmpdir)

                # Check if zip contains a single skill or multiple
                extracted = Path(tmpdir)

                # Look for SKILL.md at root
                skill_mds = list(extracted.glob("SKILL.md"))

                if skill_mds:
                    # Single skill
                    results.append(self.read_directory(str(extracted)))
                else:
                    # Multiple skills - scan subdirectories
                    for item in extracted.iterdir():
                        if item.is_dir() and (item / "SKILL.md").exists():
                            results.append(self.read_directory(str(item)))

        finally:
            if temp_dir and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)

        return results

    def read_batch(self, path: str) -> List[Dict[str, Any]]:
        """Read multiple skills from a directory"""
        results = []
        path_obj = Path(path)

        for item in path_obj.iterdir():
            if item.is_dir():
                skill_md = item / "SKILL.md"
                if skill_md.exists():
                    results.append(self.read_directory(str(item)))
            elif item.suffix in [".md", ".markdown"]:
                results.append(self.read_markdown(str(item)))
            elif item.suffix == ".zip":
                results.extend(self.read_zip(str(item)))

        return results

    def _parse_frontmatter(self, content: str) -> tuple[Dict[str, Any], str]:
        """Parse YAML frontmatter from markdown"""
        frontmatter = {}
        body = content

        # Check for YAML frontmatter (between ---)
        frontmatter_pattern = r"^---\n(.*?)\n---\n(.*)$"
        match = re.match(frontmatter_pattern, content, re.DOTALL)

        if match:
            yaml_text = match.group(1)
            body = match.group(2).strip()

            # Simple YAML parsing for common fields
            for line in yaml_text.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    frontmatter[key.strip()] = value.strip()

        return frontmatter, body

    def _read_directory_files(
        self, dir_path: Path, base_name: str
    ) -> List[Dict[str, Any]]:
        """Read all files in a directory"""
        files = []

        for file_path in dir_path.rglob("*"):
            if file_path.is_file():
                rel_path = file_path.relative_to(dir_path.parent)
                language = self._detect_language(file_path)

                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                files.append({
                    "path": str(rel_path).replace("\\", "/"),
                    "content": content,
                    "language": language,
                })

        return files

    def _detect_language(self, path: Path) -> str:
        """Detect programming language from file extension"""
        ext_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".bash": "bash",
            ".sh": "bash",
            ".md": "markdown",
            ".txt": "text",
        }
        return ext_map.get(path.suffix, "text")
