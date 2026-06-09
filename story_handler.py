import asyncio
import logging
import os
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

# .env dan yuklab olish
TELEGRAM_API_ID = int(os.getenv("TELEGRAM_API_ID", "0"))
TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH", "")
TELEGRAM_PHONE = os.getenv("TELEGRAM_PHONE", "")


async def download_story(username: str) -> list:
    """
    Telethon orqali Telegram foydalanuvchi hikoyalarini yuklab oladi.
    """
    if not TELEGRAM_API_ID or not TELEGRAM_API_HASH:
        raise Exception(
            "TELEGRAM_API_ID va TELEGRAM_API_HASH muhit o'zgaruvchilarini sozlang.\n"
            "my.telegram.org saytidan oling."
        )

    try:
        from telethon import TelegramClient
        from telethon.tl.functions.stories import GetPeerStoriesRequest

        session_file = "telegram_session"
        tmp_dir = tempfile.mkdtemp()
        downloaded_files = []

        async with TelegramClient(session_file, TELEGRAM_API_ID, TELEGRAM_API_HASH) as client:
            # Foydalanuvchini topish
            try:
                entity = await client.get_entity(username)
            except Exception as e:
                raise Exception(f"@{username} topilmadi: {str(e)}")

            # Hikoyalarni olish
            try:
                stories_result = await client(GetPeerStoriesRequest(peer=entity))
                stories = stories_result.stories.stories
            except Exception as e:
                logger.error(f"Stories fetch error: {e}")
                raise Exception(f"Hikoyalar yuklab olinmadi: {str(e)}")

            if not stories:
                return []

            for i, story in enumerate(stories):
                try:
                    media = story.media

                    if not media:
                        continue

                    # Media turini aniqlash
                    from telethon.tl.types import MessageMediaPhoto, MessageMediaDocument

                    if hasattr(media, 'photo') and media.photo:
                        # Rasm
                        file_path = os.path.join(tmp_dir, f"story_{i+1}.jpg")
                        await client.download_media(media, file=file_path)
                        if os.path.exists(file_path):
                            downloaded_files.append(file_path)

                    elif hasattr(media, 'document') and media.document:
                        # Video
                        attrs = media.document.attributes
                        file_path = os.path.join(tmp_dir, f"story_{i+1}.mp4")
                        await client.download_media(media, file=file_path)
                        if os.path.exists(file_path):
                            downloaded_files.append(file_path)

                except Exception as e:
                    logger.error(f"Story {i+1} download error: {e}")
                    continue

        return downloaded_files

    except ImportError:
        raise Exception("Telethon kutubxonasi o'rnatilmagan. `pip install telethon` buyrug'ini ishga tushiring.")
    except Exception as e:
        logger.error(f"Story download error: {e}")
        raise


async def check_telethon_session():
    """
    Telethon sessiyasini tekshirish va yaratish.
    """
    if not TELEGRAM_API_ID or not TELEGRAM_API_HASH:
        return False

    try:
        from telethon import TelegramClient

        async with TelegramClient("telegram_session", TELEGRAM_API_ID, TELEGRAM_API_HASH) as client:
            return await client.is_user_authorized()
    except Exception:
        return False
