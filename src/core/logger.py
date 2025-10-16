from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from rich.logging import RichHandler


LOG_FILE_NAME = "velocity.log"


def configure_logging(
    level: str = "INFO",
    log_dir: Optional[Path] = None,
) -> None:
    """Configure application-wide logging with console and rotating file sinks."""
    logging.captureWarnings(True)

    handlers: list[logging.Handler] = []

    rich_handler = RichHandler(rich_tracebacks=True, markup=False, show_path=False)
    rich_handler.setLevel(level)
    handlers.append(rich_handler)

    if log_dir:
        log_dir.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            log_dir / LOG_FILE_NAME,
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        handlers.append(file_handler)

    logging.basicConfig(
        level=level,
        handlers=handlers,
        format="%(message)s",
    )
