# Velocity

Velocity is an intelligent media acquisition platform built to power secure, automated content workflows. This repository currently contains the first milestone: a command-line download engine that wraps `yt-dlp` and `ffmpeg` with Velocity's configuration, logging, and queue management primitives.

## Getting Started

1. Create a virtual environment with Python 3.10+.
2. Install dependencies:
   ```
   pip install -e .[dev]
   ```
3. Run a download:
   ```
   velocity download https://youtu.be/dQw4w9WgXcQ -o downloads --format mp4
   ```

The CLI honours optional environment variables:

| Variable | Description |
| --- | --- |
| `VELOCITY_DOWNLOAD_ROOT` | Default output directory |
| `VELOCITY_TEMP_DIR` | Directory for temporary files and logs |
| `VELOCITY_MAX_CONCURRENT_DOWNLOADS` | Concurrent worker limit |
| `VELOCITY_LOG_LEVEL` | Logging verbosity (DEBUG, INFO, WARN, ERROR) |

## Tests

Run the unit test suite with:
```
pytest
```
