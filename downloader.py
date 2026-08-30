import os
import glob
import logging
from typing import Dict, Any, Optional
import yt_dlp

logger = logging.getLogger(__name__)

def download_media(url: str, output_folder: str = "downloads") -> Dict[str, Any]:
    """
    Mengunduh media (video/gambar) dari URL sosial media seperti Instagram, Facebook, TikTok, dll.
    
    Args:
        url: Link postingan / reels / video.
        output_folder: Folder penyimpanan sementara.
        
    Returns:
        dict berisi status, file_path, title, description, dan tipe media.
    """
    os.makedirs(output_folder, exist_ok=True)
    
    # Template nama file unik berdasarkan ID video/postingan
    outtmpl = os.path.join(output_folder, "%(extractor)s_%(id)s_%(epoch)s.%(ext)s")
    
    ydl_opts = {
        'outtmpl': outtmpl,
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'ignoreerrors': False,
        # Opsi tambahan untuk kompatibilitas sosial media
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        }
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Ekstrak info dan lakukan download
            info = ydl.extract_info(url, download=True)
            
            if not info:
                return {
                    "success": False,
                    "error": "Tidak dapat mengekstrak informasi media dari link tersebut."
                }
            
            # Dapatkan path file yang baru diunduh
            downloaded_file = None
            
            # Cek dari requested_downloads jika ada
            if 'requested_downloads' in info and len(info['requested_downloads']) > 0:
                downloaded_file = info['requested_downloads'][0].get('filepath')
            
            # Jika tidak ada di requested_downloads, cari file berdasarkan id
            if not downloaded_file or not os.path.exists(downloaded_file):
                search_pattern = os.path.join(output_folder, f"*{info.get('id', '')}*")
                matching_files = glob.glob(search_pattern)
                if matching_files:
                    # Ambil file terbaru
                    downloaded_file = max(matching_files, key=os.path.getctime)

            if not downloaded_file or not os.path.exists(downloaded_file):
                return {
                    "success": False,
                    "error": "File selesai diunduh tetapi lokasi file tidak ditemukan."
                }

            # Cek ukuran file (dalam Byte)
            file_size = os.path.getsize(downloaded_file)
            ext = os.path.splitext(downloaded_file)[1].lower()
            is_video = ext in ['.mp4', '.mkv', '.webm', '.mov', '.avi']

            return {
                "success": True,
                "file_path": downloaded_file,
                "title": info.get('title', 'Media Tanpa Judul'),
                "description": info.get('description', ''),
                "uploader": info.get('uploader', 'Unknown'),
                "duration": info.get('duration', 0),
                "file_size": file_size,
                "is_video": is_video
            }

    except yt_dlp.utils.DownloadError as e:
        logger.error(f"Download error: {e}")
        return {
            "success": False,
            "error": f"Gagal mengunduh media. Pastikan postingan bersifat Publik dan link valid. (Error: {str(e)[:150]})"
        }
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {
            "success": False,
            "error": f"Terjadi kesalahan: {str(e)[:150]}"
        }
