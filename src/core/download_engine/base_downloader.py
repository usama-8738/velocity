from __future__ import annotations

import abc
import logging
from typing import Protocol

from core.download_manager.models import DownloadResult, DownloadTask

logger = logging.getLogger(__name__)


class SupportsShutdown(Protocol):
    def shutdown(self) -> None: ...


class BaseDownloader(abc.ABC):
    """Abstract downloader interface that concrete engines must implement."""

    def __init__(self) -> None:
        self._shutdown_callbacks: list[SupportsShutdown] = []

    def register_shutdown_callback(self, callback: SupportsShutdown) -> None:
        self._shutdown_callbacks.append(callback)

    def shutdown(self) -> None:
        for callback in self._shutdown_callbacks:
            try:
                callback.shutdown()
            except Exception:  # pragma: no cover - defensive guard
                logger.exception("Failed to shutdown %s callback", callback)

    @abc.abstractmethod
    def download(self, task: DownloadTask) -> DownloadResult:
        """Perform the download for the provided task."""
