from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Optional


class DownloadStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(slots=True)
class DownloadTask:
    url: str
    output_dir: Path
    filename: Optional[str] = None
    format: Optional[str] = None
    audio_only: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

    def resolve_output_path(self) -> Path:
        """Return the final file path for the download task."""
        target_dir = self.output_dir
        target_dir.mkdir(parents=True, exist_ok=True)

        if self.filename:
            return target_dir / self.filename

        return target_dir

    def yt_dlp_options(self) -> Dict[str, Any]:
        """Prepare yt-dlp options for the current task."""
        options: Dict[str, Any] = {
            "outtmpl": str(self.resolve_output_path()),
            "noplaylist": True,
            "ignoreerrors": False,
        }

        if self.audio_only:
            options.update(
                {
                    "format": self.format or "bestaudio/best",
                    "postprocessors": [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": self.format or "mp3",
                            "preferredquality": "192",
                        }
                    ],
                }
            )
        elif self.format:
            options["format"] = self.format

        return options


@dataclass(slots=True)
class DownloadResult:
    task: DownloadTask
    status: DownloadStatus
    message: str
    file_path: Optional[Path] = None
    elapsed_seconds: float = 0.0


class DownloadError(Exception):
    """Raised when a download fails unexpectedly."""

