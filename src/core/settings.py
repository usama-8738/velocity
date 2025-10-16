from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


DEFAULT_DOWNLOAD_DIR = Path.home() / "VelocityDownloads"


def _parse_bool(value: Optional[str]) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(slots=True)
class Settings:
    """Centralised runtime configuration for the Velocity core engine."""

    download_root: Path = DEFAULT_DOWNLOAD_DIR
    temp_dir: Path = field(default_factory=lambda: Path.home() / ".velocity" / "tmp")
    max_concurrent_downloads: int = 3
    log_level: str = "INFO"
    verify_ssl: bool = True

    @classmethod
    def load(cls) -> "Settings":
        """Initialise settings from environment variables, falling back to defaults."""
        download_root = Path(
            os.getenv("VELOCITY_DOWNLOAD_ROOT", DEFAULT_DOWNLOAD_DIR.as_posix())
        )

        temp_dir = Path(
            os.getenv("VELOCITY_TEMP_DIR", (Path.home() / ".velocity" / "tmp").as_posix())
        )

        max_concurrent_downloads = int(
            os.getenv("VELOCITY_MAX_CONCURRENT_DOWNLOADS", "3")
        )

        log_level = os.getenv("VELOCITY_LOG_LEVEL", "INFO").upper()
        verify_ssl = not _parse_bool(os.getenv("VELOCITY_DISABLE_SSL"))

        settings = cls(
            download_root=download_root,
            temp_dir=temp_dir,
            max_concurrent_downloads=max_concurrent_downloads,
            log_level=log_level,
            verify_ssl=verify_ssl,
        )
        settings.ensure_directories()
        return settings

    def ensure_directories(self) -> None:
        """Guarantee that required directories exist before the engine starts."""
        for directory in (self.download_root, self.temp_dir):
            directory.mkdir(parents=True, exist_ok=True)
