from __future__ import annotations

import logging
import threading
from queue import Empty, Queue
from typing import Callable, Optional

from core.download_engine.base_downloader import BaseDownloader
from core.download_manager.models import DownloadResult, DownloadStatus, DownloadTask
from core.download_manager.queue_manager import DownloadQueue

logger = logging.getLogger(__name__)


class DownloadManager:
    """Coordinate download workers that share a single downloader instance."""

    def __init__(
        self,
        downloader: BaseDownloader,
        worker_count: int = 1,
        result_callback: Optional[Callable[[DownloadResult], None]] = None,
    ) -> None:
        if worker_count < 1:
            raise ValueError("worker_count must be at least 1")

        self.downloader = downloader
        self.worker_count = worker_count
        self.queue = DownloadQueue()
        self.result_callback = result_callback
        self._results: Queue[DownloadResult] = Queue()
        self._workers: list[threading.Thread] = []
        self._shutdown_event = threading.Event()

    def start(self) -> None:
        if self._workers:
            return

        for index in range(self.worker_count):
            worker = threading.Thread(
                target=self._worker_loop,
                name=f"VelocityDownloadWorker-{index}",
                daemon=True,
            )
            worker.start()
            self._workers.append(worker)

    def stop(self) -> None:
        logger.debug("Shutting down download manager")
        self._shutdown_event.set()
        self.queue.mark_finished()
        for worker in self._workers:
            worker.join(timeout=2)
        self.downloader.shutdown()

    def enqueue(self, task: DownloadTask) -> None:
        logger.debug("Queueing task | url=%s", task.url)
        self.queue.put(task)

    def get_result(self, timeout: Optional[float] = None) -> Optional[DownloadResult]:
        try:
            return self._results.get(timeout=timeout)
        except Empty:
            return None

    def _worker_loop(self) -> None:
        while not self._shutdown_event.is_set():
            task = self.queue.safe_get()
            if task is None:
                continue
            try:
                result = self.downloader.download(task)
            except Exception as exc:
                logger.exception("Worker failed to process task | url=%s", task.url)
                result = DownloadResult(
                    task=task,
                    status=DownloadStatus.FAILED,
                    message=str(exc),
                )

            self.queue.task_done()
            self._results.put(result)
            if self.result_callback:
                try:
                    self.result_callback(result)
                except Exception:  # pragma: no cover - defensive
                    logger.exception("Result callback failed | url=%s", task.url)
