import os
import logging
import asyncio
import tempfile
import aiohttp
import aiofiles
from pathlib import Path

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)
from telegram.constants import ChatAction

from shazam_handler import identify_song
from downloader_handler import download_video
from story_handler import download_story

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# ─── /start ────────────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 *Xush kelibsiz!*\n\n"
        "Men quyidagi xizmatlarni taqdim etaman:\n\n"
        "🎵 *Qo'shiq aniqlash (Shazam)*\n"
        "  → Ovozli xabar yoki audio yuboring\n"
        "  → Qo'shiq matnini yuboring\n\n"
        "📥 *Video yuklovchi*\n"
        "  → YouTube, Instagram, TikTok, X (Twitter) havolasini yuboring\n\n"
        "📖 *Telegram hikoyalar*\n"
        "  → `/story @username` buyrug'ini yuboring\n\n"
        "❓ Yordam uchun /help"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ─── /help ─────────────────────────────────────────────────────────────────────
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 *Yordam*\n\n"
        "*🎵 Qo'shiq aniqlash:*\n"
        "  • Ovozli xabar yuboring\n"
        "  • Audio fayl yuboring\n"
        "  • Qo'shiq nomini yozing\n\n"
        "*📥 Video yuklab olish:*\n"
        "  • YouTube havolasini yuboring\n"
        "  • Instagram post/reels havolasini yuboring\n"
        "  • TikTok video havolasini yuboring\n"
        "  • X (Twitter) video havolasini yuboring\n\n"
        "*📖 Telegram hikoyalar:*\n"
        "  • `/story @username` — foydalanuvchi hikoyalarini yuklab olish\n\n"
        "*📊 Boshqa buyruqlar:*\n"
        "  • /start — Bosh menu\n"
        "  • /help — Yordam\n"
        "  • /about — Bot haqida"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ─── /about ────────────────────────────────────────────────────────────────────
async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🤖 *Bot haqida*\n\n"
        "Bu bot quyidagi texnologiyalar asosida ishlaydi:\n"
        "• Shazam API — musiqa aniqlash\n"
        "• yt-dlp — video yuklab olish\n"
        "• Telethon — Telegram hikoyalar\n\n"
        "📌 Versiya: 1.0.0"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ─── Audio / Voice xabar — Shazam ─────────────────────────────────────────────
async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    await message.chat.send_action(ChatAction.TYPING)

    status_msg = await message.reply_text("🎵 Qo'shiq aniqlanmoqda... iltimos kuting")

    try:
        if message.voice:
            file = await message.voice.get_file()
            ext = "ogg"
        elif message.audio:
            file = await message.audio.get_file()
            ext = "mp3"
        elif message.video_note:
            file = await message.video_note.get_file()
            ext = "mp4"
        else:
            await status_msg.edit_text("❌ Fayl turi qo'llab-quvvatlanmaydi.")
            return

        with tempfile.NamedTemporaryFile(suffix=f".{ext}", delete=False) as tmp:
            tmp_path = tmp.name

        await file.download_to_drive(tmp_path)
        result = await identify_song(tmp_path)
        os.unlink(tmp_path)

        if result:
            text = (
                f"🎵 *Qo'shiq topildi!*\n\n"
                f"🎤 *Artist:* {result.get('artist', 'Noma\'lum')}\n"
                f"🎶 *Nom:* {result.get('title', 'Noma\'lum')}\n"
                f"💿 *Album:* {result.get('album', 'Noma\'lum')}\n"
                f"📅 *Yil:* {result.get('year', 'Noma\'lum')}\n"
            )
            if result.get("youtube_url"):
                text += f"\n🔗 [YouTube da eshiting]({result['youtube_url']})"
            if result.get("spotify_url"):
                text += f"\n🎧 [Spotify]({result['spotify_url']})"

            await status_msg.edit_text(text, parse_mode="Markdown", disable_web_page_preview=True)
        else:
            await status_msg.edit_text(
                "❌ Qo'shiq aniqlanmadi.\n\n"
                "💡 Maslahat: Tozaroq audio yuboring yoki qo'shiq nomini yozing."
            )
    except Exception as e:
        logger.error(f"Audio handler error: {e}")
        await status_msg.edit_text(f"❌ Xatolik yuz berdi: {str(e)}")


# ─── Text xabar — URL yoki qo'shiq nomi ───────────────────────────────────────
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    # URL tekshirish
    video_sites = [
        "youtube.com", "youtu.be",
        "instagram.com",
        "tiktok.com",
        "twitter.com", "x.com",
        "fb.com", "facebook.com",
        "vimeo.com",
    ]

    is_url = any(site in text.lower() for site in video_sites)

    if is_url:
        await handle_video_url(update, context, text)
    else:
        # Qo'shiq nomi orqali qidirish
        await handle_song_search(update, context, text)


async def handle_video_url(update: Update, context: ContextTypes.DEFAULT_TYPE, url: str):
    status_msg = await update.message.reply_text("⏳ Video yuklanmoqda... iltimos kuting")
    await update.message.chat.send_action(ChatAction.UPLOAD_VIDEO)

    try:
        result = await download_video(url)

        if result and result.get("file_path"):
            file_path = result["file_path"]
            caption = (
                f"📥 *{result.get('title', 'Video')}*\n"
                f"⏱ Davomiyligi: {result.get('duration', 'N/A')}\n"
                f"📦 Hajmi: {result.get('filesize', 'N/A')}"
            )

            await status_msg.edit_text("📤 Telegram ga yuborilmoqda...")

            with open(file_path, "rb") as video_file:
                await update.message.reply_video(
                    video=video_file,
                    caption=caption,
                    parse_mode="Markdown",
                    supports_streaming=True,
                )

            os.unlink(file_path)
            await status_msg.delete()
        else:
            await status_msg.edit_text(
                "❌ Video yuklab olinmadi.\n\n"
                "Sabablari:\n"
                "• Video yopiq yoki o'chirilgan\n"
                "• Havola noto'g'ri\n"
                "• Video hajmi juda katta (>50MB)"
            )
    except Exception as e:
        logger.error(f"Video download error: {e}")
        await status_msg.edit_text(f"❌ Xatolik: {str(e)[:200]}")


async def handle_song_search(update: Update, context: ContextTypes.DEFAULT_TYPE, query: str):
    if len(query) < 2:
        return

    status_msg = await update.message.reply_text(f"🔍 *{query}* qidirilyapti...")

    try:
        from shazam_handler import search_song
        results = await search_song(query)

        if results:
            text = f"🎵 *'{query}' uchun natijalar:*\n\n"
            for i, song in enumerate(results[:5], 1):
                text += f"{i}. 🎤 {song.get('artist')} — {song.get('title')}\n"

            await status_msg.edit_text(text, parse_mode="Markdown")
        else:
            await status_msg.edit_text(
                f"❌ *{query}* uchun hech narsa topilmadi.\n\n"
                "💡 Video yuklab olish uchun havola yuboring.\n"
                "🎵 Musiqa aniqlash uchun ovozli xabar yuboring."
            )
    except Exception as e:
        logger.error(f"Song search error: {e}")
        await status_msg.edit_text("❌ Qidirishda xatolik yuz berdi.")


# ─── /story buyrugi ────────────────────────────────────────────────────────────
async def story_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "❌ Foydalanish: `/story @username`\n\n"
            "Misol: `/story @durov`",
            parse_mode="Markdown"
        )
        return

    username = context.args[0].lstrip("@")
    status_msg = await update.message.reply_text(f"📖 @{username} hikoyalari yuklanmoqda...")

    try:
        stories = await download_story(username)

        if not stories:
            await status_msg.edit_text(
                f"❌ @{username} foydalanuvchisining hikoyalari topilmadi.\n\n"
                "Sabablari:\n"
                "• Foydalanuvchi mavjud emas\n"
                "• Hikoyalar yo'q yoki muddati o'tgan\n"
                "• Maxfiylik sozlamalari"
            )
            return

        await status_msg.edit_text(f"📤 {len(stories)} ta hikoya yuborilmoqda...")

        for i, story_path in enumerate(stories, 1):
            try:
                if story_path.endswith(('.mp4', '.avi', '.mov')):
                    with open(story_path, 'rb') as f:
                        await update.message.reply_video(
                            video=f,
                            caption=f"📖 @{username} hikoyasi {i}/{len(stories)}"
                        )
                else:
                    with open(story_path, 'rb') as f:
                        await update.message.reply_photo(
                            photo=f,
                            caption=f"📖 @{username} hikoyasi {i}/{len(stories)}"
                        )
                os.unlink(story_path)
                await asyncio.sleep(0.5)
            except Exception as e:
                logger.error(f"Story send error: {e}")

        await status_msg.edit_text(f"✅ @{username} ning {len(stories)} ta hikoyasi yuborildi!")

    except Exception as e:
        logger.error(f"Story command error: {e}")
        await status_msg.edit_text(f"❌ Xatolik: {str(e)[:200]}")


# ─── Main ──────────────────────────────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about_command))
    app.add_handler(CommandHandler("story", story_command))

    # Audio / Voice
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO | filters.VIDEO_NOTE, handle_audio))

    # Text
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("Bot ishga tushdi...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
