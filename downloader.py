import os
import sys
import time
import re
import yt_dlp
from PySide6.QtCore import QThread, Signal, QObject
from logger import Logger
from settings_manager import SettingsManager

class MetadataFetcher(QThread):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, url: str):
        super().__init__()
        self.url = url
        self.settings = SettingsManager()

    def run(self):
        Logger().log_info(f"Fetching metadata for: {self.url}")
        
        ydl_opts = {
            'noplaylist': True,
            'quiet': True,
            'no_warnings': True,
        }

        # Apply browser cookies if configured
        browser_cookies = self.settings.get("browser_cookies_source")
        if browser_cookies and browser_cookies != "None":
            ydl_opts['cookiesfrombrowser'] = (browser_cookies.lower(),)

        # Apply cookies file if configured
        cookies_file = self.settings.get("cookies_file_path")
        if cookies_file and os.path.exists(cookies_file):
            ydl_opts['cookiefile'] = cookies_file

        # Apply proxy if configured
        proxy = self.settings.get("proxy")
        if proxy:
            ydl_opts['proxy'] = proxy

        # Check if custom ffmpeg location is provided in settings
        ffmpeg_path = self.settings.get("ffmpeg_path")
        if ffmpeg_path and os.path.exists(ffmpeg_path):
            ydl_opts['ffmpeg_location'] = ffmpeg_path

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=False)
                if not info:
                    self.error.emit("Failed to retrieve video details.")
                    return

                # If it's a playlist, extract first video or handle playlist structure
                is_playlist = 'entries' in info
                
                metadata = {
                    "is_playlist": is_playlist,
                    "url": self.url,
                    "title": info.get("title", "Unknown Title"),
                    "duration": self._format_duration(info.get("duration")),
                    "duration_seconds": info.get("duration", 0),
                    "uploader": info.get("uploader", "Unknown Channel"),
                    "thumbnail": info.get("thumbnail", ""),
                    "id": info.get("id", ""),
                    "entries_count": len(info.get("entries", [])) if is_playlist else 1,
                    "formats_list": []
                }

                if not is_playlist:
                    # Parse formats to list resolutions and qualities
                    formats = info.get("formats", [])
                    seen_resolutions = set()
                    formats_list = []
                    
                    # Sort formats from highest to lowest resolution
                    for f in formats:
                        height = f.get("height")
                        fps = f.get("fps", 30)
                        vcodec = f.get("vcodec", "none")
                        acodec = f.get("acodec", "none")
                        
                        if height and vcodec != "none":
                            res_label = f"{height}p"
                            if fps and fps > 30:
                                res_label += f"{fps}"
                            
                            # Deduplicate and prioritize high qualities
                            if res_label not in seen_resolutions:
                                seen_resolutions.add(res_label)
                                formats_list.append({
                                    "resolution": res_label,
                                    "height": height,
                                    "fps": fps,
                                    "ext": f.get("ext", "mp4"),
                                    "vcodec": vcodec,
                                    "filesize": f.get("filesize") or f.get("filesize_approx")
                                })
                    
                    # Sort formats list descending by height
                    formats_list.sort(key=lambda x: (x["height"], x["fps"]), reverse=True)
                    metadata["formats_list"] = formats_list

                self.finished.emit(metadata)

        except Exception as e:
            Logger().log_error(f"Error fetching metadata for {self.url}", e)
            self.error.emit(str(e))

    def _format_duration(self, seconds):
        if not seconds:
            return "00:00"
        seconds = int(seconds)
        mins, secs = divmod(seconds, 60)
        hours, mins = divmod(mins, 60)
        if hours > 0:
            return f"{hours:02d}:{mins:02d}:{secs:02d}"
        return f"{mins:02d}:{secs:02d}"


class DownloadWorker(QThread):
    progress = Signal(dict) # Contains % , Speed, ETA, downloaded_size, current_operation, status
    finished = Signal(str)  # Output file path or message
    error = Signal(str)

    def __init__(self, item_id: str, url: str, options: dict):
        super().__init__()
        self.item_id = item_id
        self.url = url
        self.options = options # e.g. {"quality": "1080p", "mode": "video", "folder": "...", "subtitles": True}
        self.settings = SettingsManager()
        self._is_cancelled = False

    def run(self):
        Logger().log_info(f"Starting download for: {self.url}")
        
        # Build quality/format selectors based on user options
        quality = self.options.get("quality", "Best Available")
        mode = self.options.get("mode", "video") # "video" (Video+Audio), "audio" (Audio Only), "thumbnail", "subtitle", "metadata"
        output_folder = self.options.get("folder") or self.settings.get("download_folder")
        naming_template = self.settings.get("naming_template") or "%(title)s.%(ext)s"
        outtmpl = os.path.join(output_folder, naming_template)

        # Basic yt-dlp configurations
        ydl_opts = {
            'outtmpl': outtmpl,
            'progress_hooks': [self._progress_hook],
            'postprocess_hooks': [self._postprocess_hook],
            'quiet': True,
            'no_warnings': True,
        }

        # Check if custom ffmpeg location is provided in settings
        ffmpeg_path = self.settings.get("ffmpeg_path")
        if ffmpeg_path and os.path.exists(ffmpeg_path):
            ydl_opts['ffmpeg_location'] = ffmpeg_path

        # Handle options based on Modes
        if mode == "audio":
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320' if quality == "320kbps (if available)" else '192',
            }]
        elif mode == "thumbnail":
            ydl_opts['skip_download'] = True
        elif mode == "subtitle":
            ydl_opts['writesubtitles'] = True
            ydl_opts['writeautomaticsub'] = True
            ydl_opts['skip_download'] = True
        elif mode == "metadata":
            ydl_opts['writeinfojson'] = True
            ydl_opts['skip_download'] = True
        else:
            # Video + Audio Merge Mode
            # Dynamically fetch quality requested
            if quality == "Best Available" or not quality:
                ydl_opts['format'] = 'bestvideo+bestaudio/best'
            else:
                # Parse numeric resolution like '1080' from '1080p' or '1080p60'
                match = re.search(r'(\d+)', quality)
                if match:
                    res_num = match.group(1)
                    ydl_opts['format'] = f'bestvideo[height<={res_num}]+bestaudio/best[height<={res_num}]'
                else:
                    ydl_opts['format'] = 'bestvideo+bestaudio/best'
            
            # Ensure merge output is MP4 if possible
            ydl_opts['merge_output_format'] = 'mp4'

        # Optional features from settings
        if self.settings.get("embed_subtitles") and mode == "video":
            ydl_opts['writesubtitles'] = True
            ydl_opts['embedsubtitles'] = True
        
        if self.settings.get("embed_metadata") and mode == "video":
            ydl_opts['embedmetadata'] = True
            ydl_opts['embedthumbnail'] = True

        if self.settings.get("sponsorblock"):
            ydl_opts['postprocessors'] = ydl_opts.get('postprocessors', []) + [{
                'key': 'SponsorBlock',
                'categories': ['sponsor', 'intro', 'outro', 'selfpromo']
            }]

        # Browser cookies
        browser_cookies = self.settings.get("browser_cookies_source")
        if browser_cookies and browser_cookies != "None":
            ydl_opts['cookiesfrombrowser'] = (browser_cookies.lower(),)

        # Custom cookies path
        cookies_file = self.settings.get("cookies_file_path")
        if cookies_file and os.path.exists(cookies_file):
            ydl_opts['cookiefile'] = cookies_file

        # Proxy
        proxy = self.settings.get("proxy")
        if proxy:
            ydl_opts['proxy'] = proxy

        # Auto-update yt-dlp setup
        if self.settings.get("auto_update_ytdlp"):
            # yt_dlp handles auto update check under the hood via standard API if enabled or we can call yt_dlp.update_self()
            pass

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Support single video or playlist downloading
                info = ydl.extract_info(self.url, download=True)
                
                # Retrieve final file path
                filepath = "Completed"
                if info:
                    if 'entries' in info:
                        filepath = f"Playlist downloaded successfully inside: {output_folder}"
                    else:
                        filepath = ydl.prepare_filename(info)
                        # The actual file extension could change during merger (e.g. mp4 instead of webm/mkv)
                        base, ext = os.path.splitext(filepath)
                        if os.path.exists(base + ".mp4"):
                            filepath = base + ".mp4"
                        elif os.path.exists(base + ".mkv"):
                            filepath = base + ".mkv"

                if info and mode == "thumbnail" and not self._is_cancelled:
                    thumbnail_url = info.get("thumbnail")
                    thumbnails = info.get("thumbnails", [])
                    if thumbnails:
                        thumbnails = sorted(thumbnails, key=lambda x: (x.get("width") or 0) * (x.get("height") or 0), reverse=True)
                        thumbnail_url = thumbnails[0].get("url") or thumbnail_url
                    
                    if thumbnail_url:
                        try:
                            import requests
                            from PIL import Image
                            import io
                            
                            response = requests.get(thumbnail_url, timeout=15)
                            if response.status_code == 200:
                                dest_path = os.path.join(output_folder, "thumbnail.jpg")
                                image = Image.open(io.BytesIO(response.content))
                                if image.mode in ("RGBA", "P"):
                                    image = image.convert("RGB")
                                else:
                                    image = image.convert("RGB")
                                image.save(dest_path, "JPEG", quality=95)
                                filepath = dest_path
                                Logger().log_info(f"Successfully saved high-quality thumbnail to: {filepath}")
                            else:
                                raise Exception(f"Failed to fetch thumbnail from URL. HTTP code: {response.status_code}")
                        except Exception as e:
                            Logger().log_error(f"Manual thumbnail download failed", e)
                            raise e

                if self._is_cancelled:
                    self.error.emit("Download cancelled.")
                    return

                self.finished.emit(filepath)

        except Exception as e:
            if self._is_cancelled:
                self.error.emit("Download cancelled.")
            else:
                Logger().log_error(f"Download failed for {self.url}", e)
                self.error.emit(str(e))

    def cancel(self):
        self._is_cancelled = True
        # For yt-dlp, there is no direct cancel method inside the with block, 
        # but changing flags and exiting thread behaves cleanly in Python QThreads.

    def _progress_hook(self, d):
        if self._is_cancelled:
            raise Exception("Cancelled by user")

        status = d.get('status')
        progress_info = {
            "item_id": self.item_id,
            "status": "Downloading",
            "percent": 0.0,
            "speed": "0 KB/s",
            "eta": "Unknown",
            "downloaded_bytes": 0,
            "total_bytes": 0,
            "current_file": os.path.basename(d.get('filename', ''))
        }

        if status == 'downloading':
            # Extract downloaded size and total size
            downloaded = d.get('downloaded_bytes', 0)
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            
            percent = 0.0
            if total > 0:
                percent = (downloaded / total) * 100.0
            elif d.get('_percent_str'):
                try:
                    percent = float(d.get('_percent_str').replace('%', '').strip())
                except:
                    pass

            # Speed
            speed_val = d.get('speed', 0)
            if speed_val:
                if speed_val > 1024 * 1024:
                    speed = f"{speed_val / (1024*1024):.2f} MB/s"
                else:
                    speed = f"{speed_val / 1024:.2f} KB/s"
            else:
                speed = d.get('_speed_str', '0 KB/s')

            # ETA
            eta_val = d.get('eta', 0)
            if eta_val:
                mins, secs = divmod(eta_val, 60)
                eta = f"{mins:02d}:{secs:02d}"
            else:
                eta = d.get('_eta_str', '00:00')

            progress_info.update({
                "status": "Downloading",
                "percent": percent,
                "speed": speed,
                "eta": eta,
                "downloaded_bytes": downloaded,
                "total_bytes": total
            })
            self.progress.emit(progress_info)

        elif status == 'finished':
            progress_info.update({
                "status": "Processing",
                "percent": 100.0,
                "speed": "0 KB/s",
                "eta": "00:00",
                "current_file": "Download complete. Merging streams or post-processing..."
            })
            self.progress.emit(progress_info)

    def _postprocess_hook(self, d):
        if self._is_cancelled:
            raise Exception("Cancelled by user")
            
        status = d.get('status')
        progress_info = {
            "item_id": self.item_id,
            "status": "Post-Processing",
            "percent": 100.0,
            "speed": "0 KB/s",
            "eta": "00:00",
            "current_file": "Merging files / Injecting metadata..."
        }
        if status == 'started':
            progress_info["status"] = "Merging"
            self.progress.emit(progress_info)
        elif status == 'finished':
            progress_info["status"] = "Finalizing"
            self.progress.emit(progress_info)
