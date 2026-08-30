import os
import re
import asyncio
import logging
from threading import Thread
from http.server import HTTPServer, BaseHTTPRequestHandler
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from downloader import download_media

# Load variabel lingkungan
load_dotenv()

# Setup logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
URL_REGEX = r'(https?://[^\s]+)'

# Simple HTTP Server untuk keperluan Health Check Cloud (Render / Koyeb / Always-On)
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Bot Telegram Repost Cepat is Running 24/7!")

    def log_message(self, format, *args):
        pass  # Matikan log HTTP agar terminal bersih

def run_health_server():
    port = int(os.getenv("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    logger.info(f"Health check server berjalan di port {port}")
    server.serve_forever()

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk perintah /start."""
    user_name = update.effective_user.first_name if update.effective_user else "Teman"
    welcome_text = (
        f"👋 Halo, <b>{user_name}</b>!\n\n"
        "Saya adalah bot pengunduh video & media sosial otomatis.\n\n"
        "<b>Cara Penggunaan:</b>\n"
        "Cukup kirimkan link postingan dari:\n"
        "• 📸 <b>Instagram</b> (Reels / Postingan / Video)\n"
        "• 📘 <b>Facebook</b> (Reels / Watch / Video Post)\n"
        "• 🎵 <b>TikTok</b> (Video)\n"
        "• ▶️ <b>YouTube Shorts</b>\n\n"
        "Bot akan otomatis mengunduh dan mengirimkan videonya langsung ke sini! 🚀"
    )
    await update.message.reply_html(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk perintah /help."""
    help_text = (
        "📖 <b>Panduan Bantuan</b>\n\n"
        "1. Salin link video yang ingin Anda unduh dari Instagram/Facebook.\n"
        "2. Tempel (Paste) link tersebut langsung ke chat bot ini.\n"
        "3. Tunggu beberapa detik sampai video selesai diproses dan dikirimkan.\n\n"
        "<i>Catatan: Pastikan postingan/video yang diunduh bersifat <b>Publik</b>.</i>"
    )
    await update.message.reply_html(help_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menangani pesan teks dan mendeteksi link."""
    message_text = update.message.text
    if not message_text:
        return

    found_urls = re.findall(URL_REGEX, message_text)
    
    if not found_urls:
        await update.message.reply_text(
            "Kirimkan link postingan Instagram atau Facebook yang valid untuk mulai mengunduh. 😊\n"
            "Contoh: https://www.instagram.com/reel/..."
        )
        return

    url = found_urls[0]
    status_message = await update.message.reply_text("⏳ Sedang memproses dan mengunduh media, mohon tunggu sebentar...")

    result = await asyncio.to_thread(download_media, url)

    if not result.get("success"):
        error_msg = result.get("error", "Terjadi kesalahan saat mengunduh.")
        await status_message.edit_text(f"❌ {error_msg}")
        return

    file_path = result.get("file_path")
    file_size = result.get("file_size", 0)
    title = result.get("title", "")
    caption = f"🎬 <b>{title[:100]}</b>\n\n✅ <i>Berhasil diunduh!</i>"

    max_size_mb = 50
    if file_size > max_size_mb * 1024 * 1024:
        await status_message.edit_text(
            f"⚠️ File terlalu besar ({file_size / (1024*1024):.1f} MB). "
            f"Batas pengiriman file via Bot Telegram adalah {max_size_mb} MB."
        )
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
        return

    await status_message.edit_text("📤 Mengirim file ke Telegram...")

    try:
        if result.get("is_video"):
            with open(file_path, 'rb') as video_file:
                await update.message.reply_video(
                    video=video_file,
                    caption=caption,
                    parse_mode="HTML",
                    supports_streaming=True
                )
        else:
            with open(file_path, 'rb') as photo_file:
                await update.message.reply_photo(
                    photo=photo_file,
                    caption=caption,
                    parse_mode="HTML"
                )
        
        await status_message.delete()
        
    except Exception as e:
        logger.error(f"Gagal mengirim media ke user: {e}")
        await status_message.edit_text(f"❌ Gagal mengirim file ke Telegram: {str(e)[:100]}")
    finally:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"File sementara dibersihkan: {file_path}")
            except Exception as e:
                logger.warning(f"Gagal menghapus file sementara: {e}")

def main():
    """Fungsi utama untuk menjalankan bot."""
    if not TOKEN or TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("\n" + "="*60)
        print("❌ ERROR: TELEGRAM_BOT_TOKEN belum diisi!")
        print("Buka file '.env' atau atur Environment Variables di Cloud.")
        print("="*60 + "\n")
        return

    # Jalankan server mini di background untuk kompatibilitas Cloud 24/7
    http_thread = Thread(target=run_health_server, daemon=True)
    http_thread.start()

    print("🚀 Menjalankan Bot Telegram...")
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Bot aktif dan siap menerima pesan!")
    app.run_polling()

if __name__ == "__main__":
    main()
