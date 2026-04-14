from __future__ import annotations

import os
from pathlib import Path


def load_dotenv(path: str | os.PathLike = ".env") -> None:
    """
    Minimal .env loader (no dependencies).

    - Supports lines like KEY=VALUE
    - Ignores blank lines and lines starting with '#'
    - Does not overwrite existing environment variables
    - Supports quoted values: KEY="value"
    """
    p = Path(path)
    if not p.exists() or not p.is_file():
        return

    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue

        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()

        if not key or key in os.environ:
            continue

        if len(val) >= 2 and ((val[0] == val[-1]) and val[0] in ("'", '"')):
            val = val[1:-1]

        os.environ[key] = val

