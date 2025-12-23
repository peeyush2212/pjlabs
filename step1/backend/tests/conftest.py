from __future__ import annotations

import sys
from pathlib import Path

# Ensure the backend folder is on the import path so `import app` works
# regardless of how pytest is invoked.
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))
