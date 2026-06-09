# 🤖 Ko'p Funksiyali Telegram Bot

## 📋 Imkoniyatlar

| Funksiya | Tavsif |
|----------|--------|
| 🎵 Shazam | Ovozli xabar yoki audio orqali qo'shiqni aniqlash |
| 📥 Video Yuklovchi | YouTube, Instagram, TikTok, X/Twitter |
| 📖 Telegram Hikoyalar | `@username` orqali hikoyalarni yuklab olish |

---

## 🚀 O'rnatish

### 1. Kerakli dasturlar

```bash
# Python 3.10+ kerak
python --version

# ffmpeg o'rnatish (video konvertatsiya uchun)
# Ubuntu/Debian:
sudo apt install ffmpeg

# macOS:
brew install ffmpeg

# Windows: https://ffmpeg.org/download.html
```

### 2. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 3. `.env` faylini sozlash

```bash
# Namunadan nusxa ko'chirish
cp .env.example .env

# Tahrirlash
nano .env  # yoki boshqa muharrir
```

`.env` faylini to'ldirish:

```env
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrSTUvwxYZ
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=abcdef1234567890abcdef1234567890
TELEGRAM_PHONE=+998901234567
```

---

## 🔑 API Kalitlarini Olish

### Bot Token (majburiy)
1. Telegram da [@BotFather](https://t.me/BotFather) ga oching
2. `/newbot` buyrug'ini yuboring
3. Bot nomini kiriting
4. Tokenni `.env` ga nusxa ko'chiring

### Telegram API (hikoyalar uchun)
1. [my.telegram.org](https://my.telegram.org) ga kiring
2. Telefon raqamingiz bilan kiring
3. "API development tools" ga o'ting
4. Yangi app yarating
5. `api_id` va `api_hash` ni `.env` ga nusxa ko'chiring

---

## 📱 Telegram Sessiyasini Sozlash

Hikoyalar funksiyasi uchun bir marta bajarish kerak:

```bash
python setup_session.py
```

SMS kod va (agar mavjud bo'lsa) 2FA parolini kiriting.

---

## ▶️ Botni Ishga Tushirish

```bash
python bot.py
```

### Fon rejimida ishlatish

```bash
# Screen bilan
screen -S mybot
python bot.py
# Ctrl+A, D — ajratish

# Yoki nohup bilan
nohup python bot.py > bot.log 2>&1 &
```

---

## 🧪 Foydalanish

### Qo'shiqni aniqlash
- Ovozli xabar yuboring → Bot qo'shiq nomini topadi
- Audio fayl yuboring → Bot aniqlaydi
- Qo'shiq nomini yozing → Qidiradi

### Video yuklab olish
- YouTube: `https://youtube.com/watch?v=...`
- Instagram: `https://instagram.com/reel/...`
- TikTok: `https://tiktok.com/@user/video/...`
- X/Twitter: `https://x.com/user/status/...`

### Telegram hikoyalar
```
/story @username
/story durov
```

---

## ⚙️ Muammolarni Hal Qilish

### "ffmpeg not found"
```bash
which ffmpeg  # mavjudligini tekshirish
sudo apt install ffmpeg  # Ubuntu
```

### Instagram yuklanmaydi
`cookies.txt` faylini yarating (yt-dlp format):
```bash
yt-dlp --cookies-from-browser chrome "https://instagram.com/reel/..."
```

### Hikoyalar yuklanmaydi
```bash
python setup_session.py  # Sessiyani qayta sozlang
```

---

## 📁 Fayl Tuzilmasi

```
telegram_bot/
├── bot.py              # Asosiy bot fayli
├── shazam_handler.py   # Shazam funksiyasi
├── downloader_handler.py # Video yuklovchi
├── story_handler.py    # Telegram hikoyalar
├── setup_session.py    # Sessiya sozlash
├── requirements.txt    # Kutubxonalar
├── .env.example        # Muhit o'zgaruvchilari namunasi
└── README.md           # Bu fayl
```

---

## 📊 Texnik Ma'lumotlar

- **Python:** 3.10+
- **Bot Framework:** python-telegram-bot 21.x
- **Shazam:** shazamio (rasmiy bo'lmagan API)
- **Video:** yt-dlp (600+ sayt)
- **Hikoyalar:** Telethon (MTProto)
- **Max video hajmi:** 50 MB (Telegram limiti)

---

## ⚠️ Muhim Eslatmalar

1. Bot faqat shaxsiy foydalanish uchun
2. Mualliflik huquqlarini hurmat qiling
3. Telegram ToS ga rioya qiling
4. API kalitlarini hech kim bilan ulashmang
