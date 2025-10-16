from __future__ import annotations

import threading
from queue import Empty, Queue
from typing import Iterable, Optional

from core.download_manager.models import DownloadTask


class DownloadQueue:
    """Thread-safe download queue with support for graceful shutdown."""

    def __init__(self) -> None:
        self._queue: Queue[DownloadTask] = Queue()
        self._finished = False
        self._lock = threading.Lock()

    def put(self, task: DownloadTask) -> None:
        if self._finished:
            raise RuntimeError("Cannot add tasks after queue shutdown.")
        self._queue.put(task)

    def extend(self, tasks: Iterable[DownloadTask]) -> None:
        for task in tasks:
            self.put(task)

    def get(self, timeout: Optional[float] = None) -> DownloadTask:
        return self._queue.get(timeout=timeout)

    def task_done(self) -> None:
        self._queue.task_done()

    def mark_finished(self) -> None:
        with self._lock:
            self._finished = True

    def join(self) -> None:
        self._queue.join()

    def safe_get(self, timeout: float = 0.5) -> Optional[DownloadTask]:
        try:
            return self.get(timeout=timeout)
        except Empty:
            return None
