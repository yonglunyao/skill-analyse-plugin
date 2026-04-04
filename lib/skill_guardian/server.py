"""Skill Guardian MCP Server Entry Point"""

import sys
import os
from pathlib import Path

# Force UTF-8 encoding for stdout/stderr on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# Add lib directory to path for imports
lib_path = Path(__file__).parent.parent
sys.path.insert(0, str(lib_path))

from skill_guardian.interfaces.mcp_tools import run

if __name__ == "__main__":
    run()
