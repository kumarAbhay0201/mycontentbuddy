from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4
import threading

class DownloadError(Exception):
    pass

@dataclass
class DownloadState:
    progress: float = 0.0
    status: str = "starting"
    result: 'DownloadResult' = None
    error: str = None

# Global store for download progress
# In a production app, use Redis or a proper task queue
progress_store = {}

@dataclass(frozen=True)
class DownloadResult:
    title: str
    filename: str
    url_path: str

def download_video_task(job_id: str, url: str, quality: str):
    state = progress_store[job_id]
    
    def progress_hook(d):
        if d['status'] == 'downloading':
            try:
                # yt-dlp might include ANSI escape codes in the percent string
                import re
                p_str = d.get('_percent_str', '0%')
                clean_p = re.sub(r'\x1b\[[0-9;]*m', '', p_str).replace('%', '').strip()
                state.progress = float(clean_p)
                state.status = "downloading"
            except Exception as e:
                print(f"Hook error: {e}")
                pass
        elif d['status'] == 'finished':
            state.progress = 100.0
            state.status = "processing"

    try:
        from yt_dlp import YoutubeDL
    except ImportError as exc:
        state.error = "yt-dlp is not installed."
        state.status = "error"
        return

    download_dir = Path("app/static/downloads")
    download_dir.mkdir(parents=True, exist_ok=True)

    before = {path.name for path in download_dir.iterdir() if path.is_file()}
    
    options = {
        "outtmpl": str(download_dir / f"{job_id}-%(title).80s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
        "progress_hooks": [progress_hook],
    }

    if quality == "mp3":
        options.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })
    else:
        options["format"] = _format_for_quality(quality)

    try:
        with YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            
        after = [path for path in download_dir.iterdir() if path.is_file() and path.name not in before]
        if not after:
            raise DownloadError("No output file found.")

        output = max(after, key=lambda path: path.stat().st_mtime)
        title = info.get("title") if isinstance(info, dict) else output.stem
        state.result = DownloadResult(
            title=title or output.stem,
            filename=output.name,
            url_path=f"/static/downloads/{output.name}",
        )
        state.status = "complete"
        state.progress = 100.0
    except Exception as exc:
        state.error = str(exc)
        state.status = "error"

def start_download(url: str, quality: str) -> str:
    job_id = uuid4().hex[:10]
    progress_store[job_id] = DownloadState()
    thread = threading.Thread(target=download_video_task, args=(job_id, url, quality))
    thread.start()
    return job_id

def get_download_state(job_id: str) -> DownloadState:
    return progress_store.get(job_id)

def _format_for_quality(quality: str) -> str:
    if quality == "4k":
        return "bestvideo[height<=2160]+bestaudio/best[height<=2160]/best"
    if quality == "1440p":
        return "bestvideo[height<=1440]+bestaudio/best[height<=1440]/best"
    if quality == "1080p":
        return "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
    if quality == "720p":
        return "bestvideo[height<=720]+bestaudio/best[height<=720]/best"
    if quality == "480p":
        return "bestvideo[height<=480]+bestaudio/best[height<=480]/best"
    return "bestvideo+bestaudio/best"
