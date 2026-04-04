"""pytest configuration for skill-analyse-plugin tests."""

import sys
from pathlib import Path

# Add skill-guardian/mcp to Python path for imports
project_root = Path(__file__).parent.parent
mcp_path = project_root / "skill-guardian" / "mcp"
if str(mcp_path) not in sys.path:
    sys.path.insert(0, str(mcp_path))
