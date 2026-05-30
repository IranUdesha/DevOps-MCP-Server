"""Centralised logging utility. Always use get_logger(__name__) — never print()."""
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

_CONFIGURED = False


def _configure_root() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return

    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_format = os.getenv(
        "LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    level = getattr(logging, log_level, logging.INFO)
    formatter = logging.Formatter(log_format)

    handlers: list[logging.Handler] = []

    # Always log to stdout
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    handlers.append(stream_handler)

    # Optionally log to a rotating file
    if os.getenv("LOG_FILE_ENABLED", "false").lower() in ("true", "1", "yes"):
        log_file_path = os.getenv("LOG_FILE_PATH", "logs/mcp_logs.log")
        max_bytes = int(os.getenv("LOG_FILE_MAX_BYTES", str(10 * 1024 * 1024)))  # 10 MB
        backup_count = int(os.getenv("LOG_FILE_BACKUP_COUNT", "5"))

        # Ensure the directory exists
        Path(log_file_path).parent.mkdir(parents=True, exist_ok=True)

        file_handler = RotatingFileHandler(
            log_file_path,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        handlers.append(file_handler)

    logging.basicConfig(level=level, handlers=handlers)
    _CONFIGURED = True


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Return a configured logger for the given module name."""
    _configure_root()
    return logging.getLogger(name or __name__)
