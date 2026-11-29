import pytubefix
import ffmpeg
from mutagen.id3 import APIC, ID3, ID3NoHeaderError
import re
import sys
from pathlib import Path
from urllib.request import urlopen

FAILED_SONGS_FILE = Path(__file__).with_name("failed_songs.txt")

def download_audio_from_youtube(urls):

    for url in urls:
        title = url
        try:
            print("Downloading audio from YouTube...")
            yt = pytubefix.YouTube(url)
            title = yt.title

            safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip().rstrip(".")
            if safe_title.upper() in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(COM|LPT)[1-9]", safe_title.upper()):
                safe_title = f"_{safe_title}"
            if not safe_title:
                safe_title = yt.video_id

            print("Fetching audio stream...")
            stream = yt.streams.filter(only_audio=True).order_by("abr").desc().first()
            if stream is None:
                raise RuntimeError("No audio stream was found")

            filename = f"{safe_title}.mp3"
            print("Using ffmpeg to convert the audio stream to a .mp3 file...")

            process = (
                ffmpeg.input(stream.url)
                # .output(filename, format="flac", ar=44100, sample_fmt="s16", loglevel="error")
                .output(
                filename,
                format="mp3",
                acodec="libmp3lame",
                **{"b:a": "160k"},
                loglevel="error",
            )
                .overwrite_output()
                .global_args("-progress", "pipe:1", "-nostats")
                .run_async(pipe_stdout=True, pipe_stderr=True)
            )

            duration = None
            try:
                probe = ffmpeg.probe(stream.url)
                duration = float(probe["format"].get("duration", 0)) or None
            except Exception:
                pass

            for raw_line in process.stdout:
                line = raw_line.decode(errors="replace").strip()
                if line.startswith("out_time="):
                    out_time = line.split("=", 1)[1]
                    hours, minutes, seconds = out_time.split(":")
                    elapsed = int(hours) * 3600 + int(minutes) * 60 + float(seconds)

                    if duration:
                        percent = min(elapsed / duration * 100, 100)
                        sys.stdout.write(f"\rConverting: {percent:5.1f}%")
                    else:
                        sys.stdout.write(f"\rConverting: {elapsed:0.1f}s")
                    sys.stdout.flush()

            return_code = process.wait()
            if return_code != 0:
                error = process.stderr.read().decode(errors="replace").strip()
                raise RuntimeError(error or f"ffmpeg exited with code {return_code}")

            sys.stdout.write("\rConverting: 100.0%\n")
            print("Embedding YouTube thumbnail...")
            with urlopen(yt.thumbnail_url, timeout=30) as response:
                thumbnail_data = response.read()
                thumbnail_mime = response.headers.get_content_type()
            if not thumbnail_mime.startswith("image/"):
                raise ValueError(f"Thumbnail URL returned non-image content: {thumbnail_mime}")

            try:
                tags = ID3(filename)
            except ID3NoHeaderError:
                tags = ID3()
            tags.delall("APIC")
            tags.add(
                APIC(
                    encoding=3,
                    mime=thumbnail_mime,
                    type=3,
                    desc="Cover",
                    data=thumbnail_data,
                )
            )
            tags.save(filename, v2_version=3)
            print(f"Saved: {filename}")
        except Exception as error:
            failed_title = " ".join(str(title).splitlines()).strip() or url
            with FAILED_SONGS_FILE.open("a", encoding="utf-8") as failed_file:
                failed_file.write(f"{failed_title}\n")
            print(f"Failed to process {failed_title}: {error}")