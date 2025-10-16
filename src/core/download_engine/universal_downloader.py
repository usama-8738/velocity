from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any, Dict

from yt_dlp import YoutubeDL

from core.download_engine.base_downloader import BaseDownloader
from core.download_manager.models import (
    DownloadError,
    DownloadResult,
    DownloadStatus,
    DownloadTask,
)

logger = logging.getLogger(__name__)


class UniversalDownloader(BaseDownloader):
    """Primary downloader using yt-dlp as the extraction backend."""

    def __init__(self, verify_ssl: bool = True) -> None:
        super().__init__()
        self.verify_ssl = verify_ssl

    def _build_options(self, task: DownloadTask) -> Dict[str, Any]:
        options = {
            "nocheckcertificate": not self.verify_ssl,
            "progress_hooks": [self._progress_hook],
        }
        options.update(task.yt_dlp_options())
        return options

    def download(self, task: DownloadTask) -> DownloadResult:
        start = time.perf_counter()
        logger.info("Starting download | url=%s", task.url)
        options = self._build_options(task)

        try:
            with YoutubeDL(params=options) as ydl:
                ydl.download([task.url])

            elapsed = time.perf_counter() - start
            file_path = self._resolve_output_path(task)
            logger.info(
                "Download completed | url=%s | path=%s | elapsed=%.2fs",
                task.url,
                file_path,
                elapsed,
            )
            return DownloadResult(
                task=task,
                status=DownloadStatus.COMPLETED,
                message="Download finished successfully.",
                file_path=file_path,
                elapsed_seconds=elapsed,
            )
        except Exception as exc:  # pragma: no cover - yt-dlp raises many custom errors
            elapsed = time.perf_counter() - start
            logger.exception("Download failed | url=%s", task.url)
            raise DownloadError(str(exc)) from exc

    def _progress_hook(self, status: Dict[str, Any]) -> None:
        if status.get("status") == "downloading":
            percent = status.get("_percent_str", "").strip()
            speed = status.get("_speed_str", "").strip()
            eta = status.get("_eta_str", "").strip()
            logger.debug(
                "Progress update | percent=%s | speed=%s | eta=%s", percent, speed, eta
            )
        elif status.get("status") == "finished":
            filename = status.get("filename")
            logger.debug("Download finished writing | filename=%s", filename)

    def _resolve_output_path(self, task: DownloadTask) -> Path:
        path = task.resolve_output_path()
        if path.is_dir():
            # yt-dlp writes the filename automatically when only a directory is supplied,
            # so fall back to the directory path.
            return path
        return path
