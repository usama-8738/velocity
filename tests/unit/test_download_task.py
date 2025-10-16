from pathlib import Path

from core.download_manager.models import DownloadTask


def test_download_task_resolves_output_directory(tmp_path: Path) -> None:
    task = DownloadTask(url="https://example.com/video", output_dir=tmp_path)
    path = task.resolve_output_path()

    assert path == tmp_path


def test_download_task_builds_audio_only_options(tmp_path: Path) -> None:
    task = DownloadTask(
        url="https://example.com/audio",
        output_dir=tmp_path,
        audio_only=True,
        format="aac",
    )

    options = task.yt_dlp_options()

    assert options["format"] == "aac"
    assert options["postprocessors"][0]["preferredcodec"] == "aac"
