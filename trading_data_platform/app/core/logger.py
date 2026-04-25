from __future__ import annotations

from datetime import datetime
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "pipeline.log"


def log_step(message: str, level: str = "INFO") -> None:
    """Small file + console logger. Simple by design for a student project."""
    LOG_DIR.mkdir(exist_ok=True)
    line = f"{datetime.utcnow().isoformat()}Z | {level.upper()} | {message}"
    print(line)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
