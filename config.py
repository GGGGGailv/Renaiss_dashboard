from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
ASSET_DIR = BASE_DIR / "assets"
DB_PATH = DATA_DIR / "renaiss.db"
LOG_PATH = LOG_DIR / "app.log"

for directory in (DATA_DIR, LOG_DIR, ASSET_DIR):
    directory.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class AppConfig:
    cli_binary: str = os.getenv("RENAISS_CLI_BINARY", "renaiss")
    cli_timeout_seconds: int = 25
    default_cache_ttl_seconds: int = 30
    database_path: Path = DB_PATH
    log_path: Path = LOG_PATH
    max_log_lines: int = 300


CONFIG = AppConfig()


def configure_logging() -> None:
    """Configure rotating-like file logging without duplicating handlers."""
    root = logging.getLogger()
    if any(getattr(handler, "baseFilename", None) == str(LOG_PATH) for handler in root.handlers):
        return

    root.setLevel(logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)
