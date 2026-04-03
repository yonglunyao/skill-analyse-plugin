"""File reader for skill artifacts.

This module provides functionality to read skill files from various sources:
- Single markdown files (.md)
- Directories containing skill files
- ZIP archives containing skill files
"""

import os
import zipfile
from pathlib import Path
from typing import Dict


class FileReader:
    """Read skill files from various sources.

    The FileReader can handle three types of input:
    1. A single markdown file (.md) representing a skill
    2. A directory containing skill files
    3. A ZIP archive containing skill files

    All file contents are returned as a dictionary mapping file paths
    to their content as strings.
    """

    def read(self, path: str) -> Dict[str, str]:
        """Read skill files from the given path.

        Args:
            path: Path to a file, directory, or ZIP archive

        Returns:
            Dictionary mapping file paths to their content

        Raises:
            FileNotFoundError: If the path doesn't exist
            ValueError: If the file type is not supported
        """
        path_obj = Path(path).resolve()

        if not path_obj.exists():
            raise FileNotFoundError(f"Path not found: {path}")

        if path_obj.is_file():
            if path_obj.suffix == ".md":
                return self._read_markdown_file(path_obj)
            if path_obj.suffix == ".zip":
                return self._read_zip_file(path_obj)
            raise ValueError(
                f"Unsupported file type: {path_obj.suffix}. "
                "Expected .md or .zip"
            )

        if path_obj.is_dir():
            return self._read_directory(path_obj)

        raise ValueError(f"Unsupported path type: {path}")

    def _read_markdown_file(self, file_path: Path) -> Dict[str, str]:
        """Read a single markdown file.

        Args:
            file_path: Path to the markdown file

        Returns:
            Dictionary with a single entry mapping "skill.md" to file content
        """
        content = file_path.read_text(encoding="utf-8")
        return {"skill.md": content}

    def _read_directory(self, dir_path: Path) -> Dict[str, str]:
        """Read all files from a directory.

        Args:
            dir_path: Path to the directory

        Returns:
            Dictionary mapping file paths (relative to dir_path) to content
        """
        files = {}

        for file_path in dir_path.rglob("*"):
            if file_path.is_file():
                # Get relative path from the directory
                rel_path = file_path.relative_to(dir_path)
                # Use forward slashes for consistency
                rel_path_str = rel_path.as_posix()

                # Read file content
                content = file_path.read_text(encoding="utf-8")
                files[rel_path_str] = content

        return files

    def _read_zip_file(self, zip_path: Path) -> Dict[str, str]:
        """Read all files from a ZIP archive.

        Args:
            zip_path: Path to the ZIP file

        Returns:
            Dictionary mapping file paths (within the ZIP) to content

        Raises:
            ValueError: If the ZIP file is malformed
        """
        files = {}

        try:
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                # Get list of all files in the ZIP
                for file_info in zip_ref.infolist():
                    # Skip directories (entries ending with /)
                    if file_info.is_dir():
                        continue

                    # Read file content
                    try:
                        content = zip_ref.read(file_info.filename).decode(
                            "utf-8"
                        )
                        files[file_info.filename] = content
                    except UnicodeDecodeError:
                        # Skip files that aren't text
                        continue

        except zipfile.BadZipFile as e:
            raise ValueError(f"Invalid ZIP file: {zip_path}") from e

        return files
