# KENI Video Inspector

An open-source, offline, read-only media inspection tool for creators. Independent from KENI METHOD. No uploads or accounts required.

## Features
- Video and audio codecs, dimensions, FPS, bitrate, size and duration.
- HDR/SDR signaling (not a measurement of actual brightness).
- Optional full audio/video decoding to detect FFmpeg-reported errors.
- Generic short-form video compatibility hints, not an official TikTok validator.
- Desktop GUI, CLI and JSON reports.

## Run
Install Python 3.10+ (with Tkinter for the GUI) and [FFmpeg](https://ffmpeg.org/download.html), including FFprobe, on PATH. On Windows, the FFmpeg executables can alternatively sit beside the application. No Python packages are required to run the source.

```sh
python app.py
python inspector.py video.mp4 --decode
python -m unittest discover -s tests -v
```

## Windows build
On Windows, install PyInstaller in a virtual environment, then run `python -m PyInstaller --onefile --windowed --name KENI-Video-Inspector app.py`. The EXE still needs FFmpeg and FFprobe. The executable is unsigned.

The decode check has a ten-minute timeout and cannot detect every possible defect. No file is modified. Contributions and reproducible issue reports are welcome. Do not attach private media to public issues.

MIT license covers this project's own code, not external tools such as FFmpeg.
