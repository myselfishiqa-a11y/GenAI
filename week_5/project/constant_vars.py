import os
MODEL = "openrouter/free"

WORKSPACE_ROOT = os.path.abspath(os.environ.get("WORKSPACE_ROOT", "."))

TIMEOUT_DEFAULT = 30
MAX_OUTPUT_CHARS = 8000
MAX_GREP_RESULTS = 50

EXCLUDE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}

BLOCKED_FILES = {".env", ".env.example", "config.json"}