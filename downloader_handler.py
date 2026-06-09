import asyncio
import logging
import os
import tempfile
import re
from pathlib import Path

logger = logging.getLogger(__name__)

# Max fayl hajmi: 50MB (Telegram limiti)
MAX_FILE_SIZE = 50 * 1024 * 1024


def format_filesize(size_bytes: int) -> str:
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.1f} MB"


def format_duration(seconds: int) -> str:
    if not seconds:
        return "N/A"
    mins, secs = divmod(int(seconds), 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours}:{mins:02d}:{secs:02d}"
    return f"{mins}:{secs:02d}"


async def download_video(url: str) -> dict | None:
    """
    yt-dlp yordamida video yuklab oladi.
    YouTube, Instagram, TikTok, Twitter/X, va boshqa saytlarni qo'llab-quvvatlaydi.
    """
    try:
        import yt_dlp

        tmp_dir = tempfile.mkdtemp()
        output_template = os.path.join(tmp_dir, "%(id)s.%(ext)s")

        ydl_opts = {
            "format": "bestvideo[ext=mp4][filesize<50M]+bestaudio[ext=m4a]/best[ext=mp4][filesize<50M]/best[filesize<50M]/best",
            "outtmpl": output_template,
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "merge_output_format": "mp4",
            "postprocessors": [
                {
                    "key": "FFmpegVideoConvertor",
                    "preferedformat": "mp4",
                }
            ],
            # Instagram uchun
            "cookiefile": "cookies.txt" if os.path.exists("cookies.txt") else None,
            # Sarlavhani o'chirish
            "writethumbnail": False,
            "writeinfojson": False,
            "writesubtitles": False,
            # Timeout
            "socket_timeout": 30,
        }

        # Keraksiz optsiyalarni olib tashlash
        if not ydl_opts["cookiefile"]:
            del ydl_opts["cookiefile"]

        loop = asyncio.get_event_loop()

        def _download():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return info

        info = await loop.run_in_executor(None, _download)

        if not info:
            return None

        # Faylni topish
        video_id = info.get("id", "")
        downloaded_file = None

        for f in os.listdir(tmp_dir):
            if video_id in f or f.endswith(".mp4"):
                downloaded_file = os.path.join(tmp_dir, f)
                break

        if not downloaded_file:
            # Birinchi faylni olish
            files = list(Path(tmp_dir).glob("*"))
            if files:
                downloaded_file = str(files[0])

        if not downloaded_file or not os.path.exists(downloaded_file):
            return None

        file_size = os.path.getsize(downloaded_file)

        if file_size > MAX_FILE_SIZE:
            os.unlink(downloaded_file)
            raise Exception(f"Video hajmi juda katta: {format_filesize(file_size)} (limit: 50MB)")

        return {
            "file_path": downloaded_file,
            "title": info.get("title", "Video")[:100],
            "duration": format_duration(info.get("duration")),
            "filesize": format_filesize(file_size),
            "uploader": info.get("uploader") or info.get("channel", ""),
            "view_count": info.get("view_count"),
        }

    except Exception as e:
        logger.error(f"Video download error for {url}: {e}")
        raise


async def get_video_info(url: str) -> dict | None:
    """
    Yuklab olmasdan video ma'lumotlarini olish.
    """
    try:
        import yt_dlp

        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
        }

        loop = asyncio.get_event_loop()

        def _get_info():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                return ydl.extract_info(url, download=False)

        info = await loop.run_in_executor(None, _get_info)
        return info

    except Exception as e:
        logger.error(f"Get video info error: {e}")
        return None
