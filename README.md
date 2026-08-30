# 🤖 Telegram Social Media Downloader & Auto-Poster Bot

Bot Telegram otomatis untuk mengunduh video dan foto dari Instagram, Facebook, TikTok, dan YouTube Shorts langsung melalui chat Telegram.

---

## 📁 Struktur Folder Proyek

```text
telegram-social-bot/
├── bot.py             # Script utama bot Telegram
├── downloader.py      # Modul pengunduh video/foto (yt-dlp)
├── requirements.txt   # Daftar dependensi library Python
├── .env               # Tempat menyimpan Token Bot Telegram Anda
├── .env.example       # Contoh format file konfigurasi
└── README.md          # Panduan cara pakai
```

---

## 🚀 Cara Menjalankan Bot

### 1. Dapatkan Token Bot dari Telegram
1. Buka aplikasi **Telegram**, cari akun **`@BotFather`**.
2. Kirim perintah `/newbot`.
3. Masukkan nama bot dan username (misal: `my_downloader_bot`).
4. Salin kode **Token** yang diberikan oleh BotFather.

### 2. Isi Token di File `.env`
Buka file `.env` di folder ini, lalu masukkan token Anda:
```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ
```

### 3. Install Dependensi (Pustaka Python)
Buka terminal (PowerShell / Command Prompt) di folder ini, lalu ketik:
```bash
pip install -r requirements.txt
```

### 4. Jalankan Bot
Ketik perintah berikut di terminal:
```bash
python bot.py
```

Setelah muncul tulisan `✅ Bot aktif dan siap menerima pesan!`, buka bot Anda di Telegram, klik **Start**, dan kirimkan link postingan Reels / Video yang ingin Anda unduh! 🎉
