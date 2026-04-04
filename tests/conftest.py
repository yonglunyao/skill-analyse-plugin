"""pytest configuration for skill-analyse-plugin tests."""

import sys
from pathlib import Path

# Add lib directory to Python path for imports
project_root = Path(__file__).parent.parent
lib_path = project_root / "lib"
if str(lib_path) not in sys.path:
    sys.path.insert(0, str(lib_path))
