"""
Telegram sessiyasini sozlash skripti.
Birinchi marta ishga tushirishdan oldin bu skriptni bajaring:
    python setup_session.py
"""
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("TELEGRAM_API_ID", "0"))
API_HASH = os.getenv("TELEGRAM_API_HASH", "")
PHONE = os.getenv("TELEGRAM_PHONE", "")


async def create_session():
    if not API_ID or not API_HASH:
        print("❌ .env faylida TELEGRAM_API_ID va TELEGRAM_API_HASH ni sozlang!")
        return

    try:
        from telethon import TelegramClient
    except ImportError:
        print("❌ Telethon o'rnatilmagan. Avval: pip install -r requirements.txt")
        return

    print("📱 Telegram sessiyasi yaratilmoqda...")
    print(f"📞 Telefon: {PHONE}")

    async with TelegramClient("telegram_session", API_ID, API_HASH) as client:
        if not await client.is_user_authorized():
            await client.send_code_request(PHONE)
            code = input("📩 SMS kodni kiriting: ")
            try:
                await client.sign_in(PHONE, code)
            except Exception as e:
                if "two-step" in str(e).lower() or "password" in str(e).lower():
                    password = input("🔐 2FA parolini kiriting: ")
                    await client.sign_in(password=password)
                else:
                    raise

        me = await client.get_me()
        print(f"✅ Muvaffaqiyatli ulandi: {me.first_name} (@{me.username})")
        print("💾 Sessiya 'telegram_session.session' faylida saqlandi.")


if __name__ == "__main__":
    asyncio.run(create_session())
