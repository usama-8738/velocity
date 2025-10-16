from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import typer

from core import Settings, configure_logging
from core.download_engine import UniversalDownloader
from core.download_manager import DownloadManager, DownloadStatus, DownloadTask

app = typer.Typer(help="Velocity media acquisition engine")


def _resolve_output_dir(settings: Settings, output_dir: Optional[Path]) -> Path:
    return output_dir or settings.download_root


@app.command()
def download(
    url: str = typer.Argument(..., help="URL to download"),
    output_dir: Optional[Path] = typer.Option(
        None, "--output-dir", "-o", help="Target directory for the resulting file"
    ),
    filename: Optional[str] = typer.Option(
        None, "--filename", help="Explicit filename (include extension)"
    ),
    format: Optional[str] = typer.Option(
        None, "--format", "-f", help="Preferred format (mp4, mp3, bestvideo+bestaudio, ...)"
    ),
    audio_only: bool = typer.Option(False, "--audio-only", help="Download audio track only"),
    workers: Optional[int] = typer.Option(
        None, "--workers", "-w", help="Override the maximum number of concurrent workers"
    ),
) -> None:
    """Download a single media resource using the Velocity core engine."""
    settings = Settings.load()
    configure_logging(settings.log_level, settings.temp_dir)
    logger = logging.getLogger("velocity.cli")

    worker_count = workers or settings.max_concurrent_downloads
    downloader = UniversalDownloader(verify_ssl=settings.verify_ssl)

    result_holder: list = []

    def _on_result(result):
        result_holder.append(result)
        status_tag = "[OK]" if result.status == DownloadStatus.COMPLETED else "[FAIL]"
        logger.info("%s %s", status_tag, result.message)

    manager = DownloadManager(
        downloader=downloader, worker_count=worker_count, result_callback=_on_result
    )

    try:
        manager.start()
        task = DownloadTask(
            url=url,
            output_dir=_resolve_output_dir(settings, output_dir),
            filename=filename,
            format=format,
            audio_only=audio_only,
        )
        manager.enqueue(task)
        manager.queue.join()
        manager.stop()
    except Exception as exc:
        manager.stop()
        logger.exception("The download could not be completed.")
        raise typer.Exit(code=1) from exc

    if not result_holder:
        logger.error("No result produced for the download task.")
        raise typer.Exit(code=1)

    result = result_holder[-1]
    if result.status != DownloadStatus.COMPLETED:
        logger.error("Download failed: %s", result.message)
        raise typer.Exit(code=1)

    logger.info("File saved to %s", result.file_path or task.output_dir)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
