# SP2LA

A Python command-line app that downloads audio from YouTube and converts it to
160 kbps MP3 files.

## Requirements

- **Python 3.10 or newer**. The menu in `main.py` uses `match`/`case`, which
  requires Python 3.10+.
- **`pytubefix`**: retrieves YouTube video and audio-stream information.
- **`mutagen`**: embeds the YouTube thumbnail as MP3 cover art.
- **`ffmpeg-python`**: lets the Python code invoke FFmpeg.
- **FFmpeg for Windows**: the actual audio converter. `ffmpeg-python` does not
  include the FFmpeg executable. Use a Windows build that includes the
  `libmp3lame` encoder.
- Internet access to retrieve audio from YouTube.

`ffprobe` is used to estimate conversion progress. If it is unavailable, the
app falls back to showing elapsed time.

## Install on Windows

Open PowerShell in the project folder. Create a virtual environment and install
the Python packages:

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install pytubefix ffmpeg-python mutagen
```

Confirm that the Python version shown by the first command is 3.10 or newer.

Download and install a Windows FFmpeg build from the
[FFmpeg download page](https://ffmpeg.org/download.html#build-windows). Add the
build's `bin` folder (the folder containing `ffmpeg.exe`) to your Windows
`PATH`, then open a new PowerShell window and verify the commands are available:

```powershell
ffmpeg -version
ffprobe -version
```

The FFmpeg build must include the `libmp3lame` encoder used by this app.

## Run

From the project folder:

```powershell
.\.venv\Scripts\python.exe main.py
```

Choose whether to enter one YouTube URL or provide a text file containing one
URL per line. Blank lines in the URL file are ignored. Failed song titles are
appended to `failed_songs.txt`. The YouTube thumbnail is embedded in each MP3
as its front-cover artwork.
