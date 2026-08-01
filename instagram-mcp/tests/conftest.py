import os
import sys
from pathlib import Path

# Make `graph`, `auth`, `server`, and `tools.*` importable regardless of the
# directory pytest is invoked from.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Set dummy credentials *before* anything imports server.py, whose module-level
# load_dotenv() would otherwise pull real secrets from the project's .env.
# python-dotenv's load_dotenv() defaults to override=False, so these win.
os.environ.setdefault("INSTAGRAM_TOKEN", "test-token")
os.environ.setdefault("INSTAGRAM_USER_ID", "999999")
os.environ.setdefault("INSTAGRAM_APP_SECRET", "test-secret")
os.environ.pop("INSTAGRAM_TOKEN_EXPIRES_AT", None)
