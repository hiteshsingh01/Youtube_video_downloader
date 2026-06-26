import os
import sys
import webbrowser
import time
import json
import requests
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QComboBox, QProgressBar, 
    QListWidget, QListWidgetItem, QFileDialog, QDialog, QFormLayout, 
    QCheckBox, QMessageBox, QTabWidget, QTextEdit, QGroupBox, QMenu, QSplitter,
    QSystemTrayIcon, QStyle
)
from PySide6.QtCore import Qt, QSize, Slot, QMimeData, QThread, Signal
from PySide6.QtGui import QIcon, QFont, QPalette, QColor, QDragEnterEvent, QDropEvent

# Import architecture modules
from logger import Logger
from settings_manager import SettingsManager
from history_manager import HistoryManager
from downloader import MetadataFetcher, DownloadWorker

# Define Modern Color Schemes
DARK_PALETTE_CSS = """
QMainWindow {
    background-color: #121214;
}
QWidget {
    background-color: #121214;
    color: #f3f4f6;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QGroupBox {
    font-weight: bold;
    border: 1px solid #2d2d34;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 15px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
}
QLineEdit, QComboBox, QTextEdit {
    background-color: #1e1e24;
    border: 1px solid #3a3f50;
    border-radius: 6px;
    padding: 6px 12px;
    color: #ffffff;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #3b82f6;
}
QPushButton {
    background-color: #2563eb;
    color: white;
    font-weight: 600;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
}
QPushButton:hover {
    background-color: #1d4ed8;
}
QPushButton:pressed {
    background-color: #1e40af;
}
QPushButton:disabled {
    background-color: #374151;
    color: #9ca3af;
}
QPushButton#secondaryBtn {
    background-color: #2a2a35;
    border: 1px solid #3a3f50;
    color: #f3f4f6;
}
QPushButton#secondaryBtn:hover {
    background-color: #32323f;
}
QPushButton#dangerBtn {
    background-color: #dc2626;
}
QPushButton#dangerBtn:hover {
    background-color: #b91c1c;
}
QProgressBar {
    border: 1px solid #2d2d34;
    border-radius: 6px;
    text-align: center;
    background-color: #1e1e24;
    color: white;
    font-weight: bold;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3b82f6, stop:1 #2563eb);
    border-radius: 5px;
}
QListWidget {
    background-color: #1e1e24;
    border: 1px solid #2d2d34;
    border-radius: 8px;
    padding: 5px;
}
QListWidget::item {
    padding: 10px;
    border-bottom: 1px solid #2d2d34;
}
QListWidget::item:selected {
    background-color: #2a2a35;
    color: #3b82f6;
    font-weight: bold;
    border-radius: 6px;
}
QTabWidget::pane {
    border: 1px solid #2d2d34;
    background: #121214;
    border-radius: 8px;
}
QTabBar::tab {
    background: #1e1e24;
    border: 1px solid #2d2d34;
    padding: 8px 16px;
    margin-right: 4px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}
QTabBar::tab:selected {
    background: #2563eb;
    color: white;
}
"""

LIGHT_PALETTE_CSS = """
QMainWindow {
    background-color: #f9fafb;
}
QWidget {
    background-color: #f9fafb;
    color: #1f2937;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QGroupBox {
    font-weight: bold;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 15px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
}
QLineEdit, QComboBox, QTextEdit {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 6px 12px;
    color: #1f2937;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #2563eb;
}
QPushButton {
    background-color: #2563eb;
    color: white;
    font-weight: 600;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
}
QPushButton:hover {
    background-color: #1d4ed8;
}
QPushButton:pressed {
    background-color: #1e40af;
}
QPushButton:disabled {
    background-color: #e5e7eb;
    color: #9ca3af;
}
QPushButton#secondaryBtn {
    background-color: #f3f4f6;
    border: 1px solid #d1d5db;
    color: #1f2937;
}
QPushButton#secondaryBtn:hover {
    background-color: #e5e7eb;
}
QPushButton#dangerBtn {
    background-color: #ef4444;
}
QPushButton#dangerBtn:hover {
    background-color: #dc2626;
}
QProgressBar {
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    text-align: center;
    background-color: #f3f4f6;
    color: #1f2937;
    font-weight: bold;
}
QProgressBar::chunk {
    background-color: #2563eb;
    border-radius: 5px;
}
QListWidget {
    background-color: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 5px;
}
QListWidget::item {
    padding: 10px;
    border-bottom: 1px solid #f3f4f6;
}
QListWidget::item:selected {
    background-color: #eff6ff;
    color: #2563eb;
    font-weight: bold;
    border-radius: 6px;
}
QTabWidget::pane {
    border: 1px solid #e5e7eb;
    background: #f9fafb;
    border-radius: 8px;
}
QTabBar::tab {
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    padding: 8px 16px;
    margin-right: 4px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}
QTabBar::tab:selected {
    background: #2563eb;
    color: white;
}
"""


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = SettingsManager()
        self.setWindowTitle("Zarek Downloader - Settings")
        self.resize(540, 570)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        form = QFormLayout()

        # Download Folder
        self.folder_layout = QHBoxLayout()
        self.folder_input = QLineEdit(self.settings.get("download_folder"))
        self.browse_btn = QPushButton("Browse")
        self.browse_btn.setObjectName("secondaryBtn")
        self.browse_btn.clicked.connect(self.browse_folder)
        self.folder_layout.addWidget(self.folder_input)
        self.folder_layout.addWidget(self.browse_btn)
        form.addRow("Download Directory:", self.folder_layout)

        # Max simultaneous downloads
        self.max_downloads_combo = QComboBox()
        self.max_downloads_combo.addItems(["1", "2", "3", "4", "5", "10"])
        self.max_downloads_combo.setCurrentText(str(self.settings.get("max_simultaneous")))
        form.addRow("Max Concurrent Downloads:", self.max_downloads_combo)

        # Preferred format
        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP4 (Video + Audio)", "MP3 (Audio Only)", "MKV (Video + Audio)"])
        self.format_combo.setCurrentText(self.settings.get("preferred_format"))
        form.addRow("Preferred File Format:", self.format_combo)

        # File naming template
        self.naming_combo = QComboBox()
        self.naming_combo.addItems(["%(title)s.%(ext)s", "%(uploader)s - %(title)s.%(ext)s"])
        self.naming_combo.setCurrentText(self.settings.get("naming_template"))
        form.addRow("Naming Structure:", self.naming_combo)

        # Cookies Integration
        self.browser_cookies_combo = QComboBox()
        self.browser_cookies_combo.addItems(["None", "Chrome", "Firefox", "Edge"])
        self.browser_cookies_combo.setCurrentText(self.settings.get("browser_cookies_source"))
        form.addRow("Fetch Cookies from Browser:", self.browser_cookies_combo)

        # Proxy Support
        self.proxy_input = QLineEdit(self.settings.get("proxy"))
        self.proxy_input.setPlaceholderText("e.g. http://127.0.0.1:8080 or socks5://127.0.0.1:1080")
        form.addRow("HTTP/SOCKS Proxy URL:", self.proxy_input)

        # FFmpeg Directory Path
        self.ffmpeg_layout = QHBoxLayout()
        self.ffmpeg_input = QLineEdit(self.settings.get("ffmpeg_path"))
        self.ffmpeg_input.setPlaceholderText("Directory containing ffmpeg.exe (e.g. C:\\ffmpeg\\bin)")
        self.ffmpeg_browse_btn = QPushButton("Browse")
        self.ffmpeg_browse_btn.setObjectName("secondaryBtn")
        self.ffmpeg_browse_btn.clicked.connect(self.browse_ffmpeg)
        self.ffmpeg_layout.addWidget(self.ffmpeg_input)
        self.ffmpeg_layout.addWidget(self.ffmpeg_browse_btn)
        form.addRow("FFmpeg Bin Directory:", self.ffmpeg_layout)

        # Gemini API Key Input
        self.gemini_key_input = QLineEdit(self.settings.get("gemini_api_key"))
        self.gemini_key_input.setPlaceholderText("Enter your Gemini API Key here")
        self.gemini_key_input.setEchoMode(QLineEdit.Password)
        form.addRow("Gemini API Key:", self.gemini_key_input)

        # Optional Features checkboxes
        self.embed_subs_check = QCheckBox("Embed Subtitles inside final MP4 video")
        self.embed_subs_check.setChecked(self.settings.get("embed_subtitles"))
        form.addRow("", self.embed_subs_check)

        self.embed_meta_check = QCheckBox("Inject detailed Metadata & Cover Art Thumbnail")
        self.embed_meta_check.setChecked(self.settings.get("embed_metadata"))
        form.addRow("", self.embed_meta_check)

        self.auto_update_check = QCheckBox("Auto-update yt-dlp on program launch")
        self.auto_update_check.setChecked(self.settings.get("auto_update_ytdlp"))
        form.addRow("", self.auto_update_check)

        layout.addLayout(form)

        # Bottom buttons
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Save Config")
        self.save_btn.clicked.connect(self.save_settings)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("secondaryBtn")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addWidget(self.save_btn)
        layout.addLayout(btn_layout)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Download Directory", self.folder_input.text())
        if folder:
            self.folder_input.setText(folder)

    def browse_ffmpeg(self):
        folder = QFileDialog.getExistingDirectory(self, "Select FFmpeg Directory (containing ffmpeg.exe)", self.ffmpeg_input.text())
        if folder:
            self.ffmpeg_input.setText(folder)

    def save_settings(self):
        self.settings.set("download_folder", self.folder_input.text())
        self.settings.set("max_simultaneous", int(self.max_downloads_combo.currentText()))
        self.settings.set("preferred_format", self.format_combo.currentText())
        self.settings.set("naming_template", self.naming_combo.currentText())
        self.settings.set("browser_cookies_source", self.browser_cookies_combo.currentText())
        self.settings.set("proxy", self.proxy_input.text())
        self.settings.set("ffmpeg_path", self.ffmpeg_input.text())
        self.settings.set("gemini_api_key", self.gemini_key_input.text())
        self.settings.set("embed_subtitles", self.embed_subs_check.isChecked())
        self.settings.set("embed_metadata", self.embed_meta_check.isChecked())
        self.settings.set("auto_update_ytdlp", self.auto_update_check.isChecked())
        self.accept()


class AIStudioWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)
    status_update = Signal(str)

    def __init__(self, url: str, api_key: str):
        super().__init__()
        self.url = url
        self.api_key = api_key
        self.settings = SettingsManager()

    def run(self):
        try:
            self.status_update.emit("Extracting video metadata...")
            
            # Use yt-dlp to extract metadata
            ydl_opts = {
                'noplaylist': True,
                'quiet': True,
                'no_warnings': True,
            }
            browser_cookies = self.settings.get("browser_cookies_source")
            if browser_cookies and browser_cookies != "None":
                ydl_opts['cookiesfrombrowser'] = (browser_cookies.lower(),)
            cookies_file = self.settings.get("cookies_file_path")
            if cookies_file and os.path.exists(cookies_file):
                ydl_opts['cookiefile'] = cookies_file
            proxy = self.settings.get("proxy")
            if proxy:
                ydl_opts['proxy'] = proxy
            ffmpeg_path = self.settings.get("ffmpeg_path")
            if ffmpeg_path and os.path.exists(ffmpeg_path):
                ydl_opts['ffmpeg_location'] = ffmpeg_path

            import yt_dlp
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=False)
                if not info:
                    self.error.emit("Could not retrieve video details from URL.")
                    return
            
            title = info.get("title", "Unknown Title")
            description = info.get("description", "No description provided.")
            uploader = info.get("uploader", "Unknown Channel")
            view_count = info.get("view_count", 0)
            duration = info.get("duration", 0)
            tags = info.get("tags", [])
            categories = info.get("categories", [])
            
            self.status_update.emit("Retrieving transcript / captions...")
            # Fetch subtitles/automatic captions
            transcript = ""
            subtitles = info.get('subtitles') or {}
            auto_caps = info.get('automatic_captions') or {}

            all_caps = {}
            all_caps.update(auto_caps)
            all_caps.update(subtitles)

            lang_key = None
            for lang in ['en', 'en-US', 'en-GB']:
                if lang in all_caps:
                    lang_key = lang
                    break
            if not lang_key and all_caps:
                lang_key = list(all_caps.keys())[0]

            if lang_key:
                formats = all_caps[lang_key]
                vtt_url = None
                json3_url = None
                for fmt in formats:
                    if fmt.get('ext') == 'json3':
                        json3_url = fmt.get('url')
                    elif fmt.get('ext') == 'vtt':
                        vtt_url = fmt.get('url')
                        
                if json3_url:
                    try:
                        resp = requests.get(json3_url, timeout=10)
                        if resp.status_code == 200:
                            data = resp.json()
                            events = data.get('events', [])
                            lines = []
                            for ev in events:
                                segs = ev.get('segs', [])
                                text = "".join([s.get('utf8', '') for s in segs]).strip()
                                if text:
                                    lines.append(text)
                            transcript = " ".join(lines)
                    except:
                        pass
                        
                if not transcript and vtt_url:
                    try:
                        resp = requests.get(vtt_url, timeout=10)
                        if resp.status_code == 200:
                            vtt_text = resp.text
                            lines = []
                            for line in vtt_text.splitlines():
                                line = line.strip()
                                if not line or line.startswith('WEBVTT') or '-->' in line or line.isdigit():
                                    continue
                                lines.append(line)
                            dedup_lines = []
                            for l in lines:
                                if not dedup_lines or dedup_lines[-1] != l:
                                    dedup_lines.append(l)
                            transcript = " ".join(dedup_lines)
                    except:
                        pass

            if not transcript:
                transcript = "Transcript not available for this video."

            if len(transcript) > 15000:
                transcript = transcript[:15000] + "... [Transcript truncated]"

            self.status_update.emit("Generating SEO assets via Gemini AI...")
            
            system_prompt = (
                "You are a dedicated YouTube SEO Assistant. You only perform YouTube SEO tasks.\n"
                "You must refuse any unrelated requests such as programming, mathematics, general chat, essays, or personal questions.\n"
                "If the input is unrelated to a YouTube video or YouTube SEO, you must respond with a JSON containing an 'error' key explaining the refusal.\n\n"
                "Analyze the provided video details and generate a complete YouTube SEO optimization package.\n"
                "Your response MUST be a single raw JSON object with exactly the keys defined below. Do not wrap it in ```json or any markdown formatting.\n\n"
                "JSON Schema:\n"
                "{\n"
                "  \"titles\": [\n"
                "    \"10 clickable, human-written, high-CTR titles based on the video context...\"\n"
                "  ],\n"
                "  \"description\": \"Professional, keyword-optimized description with proper formatting, chapters overview, and strong call to action...\",\n"
                "  \"hashtags\": [\n"
                "    \"15 to 20 highly relevant hashtags starting with #, sorted by relevance...\"\n"
                "  ],\n"
                "  \"keywords\": {\n"
                "    \"primary\": [\"3-5 primary keywords...\"],\n"
                "    \"secondary\": [\"5-8 secondary keywords...\"],\n"
                "    \"long_tail\": [\"5-8 long-tail search phrases...\"]\n"
                "  },\n"
                "  \"tags\": \"tag1, tag2, tag3... (comma separated YouTube tags, up to 500 characters total)\",\n"
                "  \"thumbnail_text_ideas\": [\n"
                "    \"10 short (2-4 words) punchy, high-impact text ideas for thumbnail graphics...\"\n"
                "  ],\n"
                "  \"seo_score\": {\n"
                "    \"score\": 85,\n"
                "    \"keyword_quality\": \"Excellent/Good/etc...\",\n"
                "    \"ctr_potential\": \"Strong/Moderate/etc...\",\n"
                "    \"suggestions\": [\n"
                "      \"3-5 specific, highly actionable improvement suggestions for this video...\"\n"
                "    ]\n"
                "  }\n"
                "}"
            )

            user_content = (
                f"Video Metadata:\n"
                f"- Original Title: {title}\n"
                f"- Channel: {uploader}\n"
                f"- Original Description:\n{description}\n\n"
                f"- View Count: {view_count}\n"
                f"- Duration: {duration} seconds\n"
                f"- Video Categories: {', '.join(categories)}\n"
                f"- Video Original Tags: {', '.join(tags)}\n\n"
                f"- Transcript:\n{transcript}\n"
            )

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={self.api_key}"
            payload = {
                "contents": [{
                    "parts": [{"text": f"{system_prompt}\n\nInput Video details:\n{user_content}"}]
                }],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "temperature": 0.3
                }
            }

            headers = {"Content-Type": "application/json"}
            
            resp = requests.post(url, json=payload, headers=headers, timeout=60)
            if resp.status_code != 200:
                raise Exception(f"Gemini API returned error code {resp.status_code}: {resp.text}")

            result_json = resp.json()
            candidates = result_json.get("candidates", [])
            if not candidates:
                raise Exception("Gemini API returned empty response candidates.")

            text_response = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
            if not text_response:
                raise Exception("No text content returned from Gemini.")

            text_response = text_response.strip()
            if text_response.startswith("```json"):
                text_response = text_response[7:]
            if text_response.startswith("```"):
                text_response = text_response[3:]
            if text_response.endswith("```"):
                text_response = text_response[:-3]
            text_response = text_response.strip()

            parsed_data = json.loads(text_response)
            self.finished.emit(parsed_data)

        except Exception as e:
            Logger().log_error("AI Studio execution failed", e)
            self.error.emit(str(e))


class ZarekDownloaderWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = SettingsManager()
        self.history_mgr = HistoryManager()
        self.active_workers = {}
        self.active_queue = [] # list of dicts: {"id", "url", "options", "title", "status", "worker"}
        
        self.setWindowTitle("Zarek Downloader - High-Speed Media Downloader")
        self.resize(850, 600)
        self.setAcceptDrops(True) # Drag and drop support

        self.setup_ui()
        self.apply_theme()
        self.load_history_list()

        # Initialize native system tray notification icon
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DriveHDIcon))
        self.tray_icon.show()

        Logger().log_info("Zarek Downloader main window initialized successfully.")

    def apply_theme(self):
        theme = self.settings.get("theme")
        if theme == "Light":
            self.setStyleSheet(LIGHT_PALETTE_CSS)
        else:
            self.setStyleSheet(DARK_PALETTE_CSS)

    def setup_ui(self):
        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Header bar / Logo Area
        header_layout = QHBoxLayout()
        self.title_label = QLabel("⚡ ZAREK DOWNLOADER")
        self.title_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.title_label.setStyleSheet("color: #2563eb;")
        
        # Mode selector (Light/Dark Toggle)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark Mode", "Light Mode"])
        self.theme_combo.setCurrentText(f"{self.settings.get('theme')} Mode")
        self.theme_combo.currentTextChanged.connect(self.toggle_theme_setting)
        
        self.settings_btn = QPushButton("Settings")
        self.settings_btn.setObjectName("secondaryBtn")
        self.settings_btn.clicked.connect(self.open_settings)

        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.theme_combo)
        header_layout.addWidget(self.settings_btn)
        main_layout.addLayout(header_layout)

        # Input URL box with Drag and drop indicator
        input_group = QGroupBox("Analyze URL (Supports Youtube, Playlists, Shorts & channels)")
        input_layout = QVBoxLayout(input_group)

        url_row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste YouTube Video/Playlist URL here, or drag & drop it...")
        self.url_input.setMinimumHeight(35)
        
        self.analyze_btn = QPushButton("Analyze Link")
        self.analyze_btn.setMinimumHeight(35)
        self.analyze_btn.clicked.connect(self.analyze_url)

        url_row.addWidget(self.url_input)
        url_row.addWidget(self.analyze_btn)
        input_layout.addLayout(url_row)

        self.drag_lbl = QLabel("💡 Tip: Drag & drop URLs directly into this window to analyze them instantly.")
        self.drag_lbl.setStyleSheet("color: #9ca3af; font-size: 11px;")
        input_layout.addWidget(self.drag_lbl)
        main_layout.addWidget(input_group)

        # Middle Area Splitter (Metadata Panel & Downloads Queue)
        splitter = QSplitter(Qt.Horizontal)

        # Left Panel: Info and format picker
        self.info_panel = QGroupBox("Active Media Analysis")
        info_layout = QVBoxLayout(self.info_panel)

        self.thumbnail_lbl = QLabel("[No thumbnail fetched]")
        self.thumbnail_lbl.setAlignment(Qt.AlignCenter)
        self.thumbnail_lbl.setMinimumSize(220, 120)
        self.thumbnail_lbl.setStyleSheet("border: 1px dashed #3a3f50; border-radius: 6px; background-color: #1e1e24;")

        self.media_title_lbl = QLabel("Title: --")
        self.media_title_lbl.setWordWrap(True)
        self.media_title_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))

        self.media_meta_lbl = QLabel("Channel: -- \nDuration: --")

        # Config dropdowns
        form_layout = QFormLayout()
        
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Best Available"])
        form_layout.addRow("Format Quality:", self.quality_combo)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems([
            "Download Video + Audio", 
            "Download Audio Only (MP3)", 
            "Download Cover Thumbnail Only", 
            "Download Subtitles Only", 
            "Download Metadata JSON"
        ])
        form_layout.addRow("Download Mode:", self.mode_combo)

        info_layout.addWidget(self.thumbnail_lbl)
        info_layout.addWidget(self.media_title_lbl)
        info_layout.addWidget(self.media_meta_lbl)
        info_layout.addLayout(form_layout)

        self.add_queue_btn = QPushButton("Add to Download Queue")
        self.add_queue_btn.clicked.connect(self.add_to_queue)
        self.add_queue_btn.setEnabled(False)
        info_layout.addWidget(self.add_queue_btn)

        splitter.addWidget(self.info_panel)

        # Right Panel: Queue / History tabs
        tabs = QTabWidget()
        
        # Queue Tab
        queue_widget = QWidget()
        queue_layout = QVBoxLayout(queue_widget)
        
        self.queue_list = QListWidget()
        queue_layout.addWidget(self.queue_list)

        queue_controls = QHBoxLayout()
        self.start_download_btn = QPushButton("Start Download")
        self.start_download_btn.clicked.connect(self.trigger_downloads)
        
        self.cancel_dl_btn = QPushButton("Cancel Selection")
        self.cancel_dl_btn.setObjectName("dangerBtn")
        self.cancel_dl_btn.clicked.connect(self.cancel_selected_queue)

        self.clear_queue_btn = QPushButton("Clear Queue")
        self.clear_queue_btn.setObjectName("secondaryBtn")
        self.clear_queue_btn.clicked.connect(self.clear_completed_queue)

        queue_controls.addWidget(self.start_download_btn)
        queue_controls.addWidget(self.cancel_dl_btn)
        queue_controls.addWidget(self.clear_queue_btn)
        queue_layout.addLayout(queue_controls)
        tabs.addTab(queue_widget, "Active Queue")

        # History Tab
        history_widget = QWidget()
        history_layout = QVBoxLayout(history_widget)
        self.history_list = QListWidget()
        self.history_list.itemDoubleClicked.connect(self.open_history_file)
        history_layout.addWidget(self.history_list)

        history_controls = QHBoxLayout()
        self.clear_hist_btn = QPushButton("Clear History")
        self.clear_hist_btn.setObjectName("secondaryBtn")
        self.clear_hist_btn.clicked.connect(self.clear_history)
        history_controls.addWidget(self.clear_hist_btn)
        history_controls.addStretch()
        history_layout.addLayout(history_controls)
        tabs.addTab(history_widget, "Completed History")

        # Logs Tab
        logs_widget = QWidget()
        logs_layout = QVBoxLayout(logs_widget)
        self.logs_text = QTextEdit()
        self.logs_text.setReadOnly(True)
        logs_layout.addWidget(self.logs_text)
        
        logs_ctrl = QHBoxLayout()
        self.refresh_logs_btn = QPushButton("Refresh Logs")
        self.refresh_logs_btn.setObjectName("secondaryBtn")
        self.refresh_logs_btn.clicked.connect(self.refresh_logs_tab)
        
        self.export_logs_btn = QPushButton("Export Log File")
        self.export_logs_btn.clicked.connect(self.export_log_file)
        
        logs_ctrl.addWidget(self.refresh_logs_btn)
        logs_ctrl.addWidget(self.export_logs_btn)
        logs_layout.addLayout(logs_ctrl)
        tabs.addTab(logs_widget, "System Logs")

        # AI Studio Tab
        ai_studio_widget = self.setup_ai_studio_tab()
        tabs.addTab(ai_studio_widget, "AI Studio")

        splitter.addWidget(tabs)
        main_layout.addWidget(splitter)

        # Speed and Global Progress Bar
        progress_group = QGroupBox("Global Download Status")
        progress_layout = QHBoxLayout(progress_group)
        
        self.global_progress = QProgressBar()
        self.global_progress.setValue(0)
        
        self.status_lbl = QLabel("Status: Idle")
        self.status_lbl.setMinimumWidth(200)

        progress_layout.addWidget(self.global_progress)
        progress_layout.addWidget(self.status_lbl)
        main_layout.addWidget(progress_group)

    # Theme toggler
    def toggle_theme_setting(self, val):
        if "Light" in val:
            self.settings.set("theme", "Light")
        else:
            self.settings.set("theme", "Dark")
        self.apply_theme()

    def open_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec_():
            self.apply_theme()
            QMessageBox.information(self, "Success", "Configuration settings saved successfully!")

    # Drag and Drop Events
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        text = event.mimeData().text().strip()
        self.url_input.setText(text)
        self.analyze_url()

    # Link analysis logic
    def analyze_url(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Invalid URL", "Please enter a YouTube video, playlist, or shorts URL.")
            return

        self.status_lbl.setText("Status: Analyzing Media Link...")
        self.analyze_btn.setEnabled(False)
        self.add_queue_btn.setEnabled(False)

        # Threaded Fetcher
        self.fetcher = MetadataFetcher(url)
        self.fetcher.finished.connect(self.on_metadata_fetched)
        self.fetcher.error.connect(self.on_metadata_error)
        self.fetcher.start()

    @Slot(dict)
    def on_metadata_fetched(self, metadata):
        self.analyze_btn.setEnabled(True)
        self.status_lbl.setText("Status: Media metadata parsed.")
        
        self.media_title_lbl.setText(f"Title: {metadata['title']}")
        uploader = metadata.get("uploader", "Unknown Channel")
        duration = metadata.get("duration", "Unknown")
        
        if metadata.get("is_playlist"):
            self.media_meta_lbl.setText(f"Type: YouTube Playlist\nItems: {metadata['entries_count']}")
            self.quality_combo.clear()
            self.quality_combo.addItems(["Best Available"])
        else:
            self.media_meta_lbl.setText(f"Channel: {uploader}\nDuration: {duration}")
            
            # Repopulate Quality combo with available qualities
            self.quality_combo.clear()
            self.quality_combo.addItem("Best Available")
            
            for fmt in metadata["formats_list"]:
                self.quality_combo.addItem(f"{fmt['resolution']} ({fmt['ext'].upper()})")

        # Load thumbnail using web URL if available
        if metadata.get("thumbnail"):
            try:
                import requests
                from PIL import Image
                from PySide6.QtGui import QPixmap, QImage
                # Download and display thumbnail
                img_data = requests.get(metadata["thumbnail"], timeout=5).content
                image = QImage()
                image.loadFromData(img_data)
                pixmap = QPixmap.fromImage(image)
                scaled = pixmap.scaled(self.thumbnail_lbl.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.thumbnail_lbl.setPixmap(scaled)
            except Exception:
                self.thumbnail_lbl.setText("[Thumbnail Fetched but cannot display]")
        else:
            self.thumbnail_lbl.setText("[No Thumbnail Available]")

        self.add_queue_btn.setEnabled(True)
        self.active_metadata = metadata

    @Slot(str)
    def on_metadata_error(self, err):
        self.analyze_btn.setEnabled(True)
        self.status_lbl.setText("Status: Error parsing URL.")
        QMessageBox.critical(self, "Scraping Error", f"Failed to retrieve video details. This could be due to rate limit, age restriction or Geo-block.\n\nError detail: {err}")

    # Add items to the Active queue
    def add_to_queue(self):
        if not hasattr(self, 'active_metadata'):
            return

        meta = self.active_metadata
        mode_text = self.mode_combo.currentText()
        
        mode = "video"
        if "Audio Only" in mode_text:
            mode = "audio"
        elif "Thumbnail" in mode_text:
            mode = "thumbnail"
        elif "Subtitles" in mode_text:
            mode = "subtitle"
        elif "Metadata" in mode_text:
            mode = "metadata"

        item_id = f"Q_{time.time()}"
        options = {
            "quality": self.quality_combo.currentText(),
            "mode": mode,
            "folder": self.settings.get("download_folder")
        }

        queue_item = {
            "id": item_id,
            "url": meta["url"],
            "title": meta["title"],
            "duration": meta["duration"],
            "options": options,
            "status": "Pending",
            "progress": 0.0,
            "speed": "0 KB/s",
            "eta": "--:--"
        }

        self.active_queue.append(queue_item)
        
        # Add to UI list widget
        self.add_queue_item_to_list(queue_item)
        Logger().log_info(f"Added item to download queue: {meta['title']} [{mode}]")
        self.add_queue_btn.setEnabled(False)

    def add_queue_item_to_list(self, item):
        list_item = QListWidgetItem()
        list_item.setData(Qt.UserRole, item["id"])
        
        # Format string
        label = f"{item['title']} | Quality: {item['options']['quality']} | Status: {item['status']}"
        list_item.setText(label)
        self.queue_list.addItem(list_item)

    # Queue downloading trigger
    def trigger_downloads(self):
        # Filter for pending downloads
        pending = [item for item in self.active_queue if item["status"] in ["Pending", "Failed"]]
        if not pending:
            QMessageBox.information(self, "Queue Empty", "No pending downloads found in the active queue.")
            return

        max_concurrent = self.settings.get("max_simultaneous")
        running_count = len([item for item in self.active_queue if item["status"] == "Downloading"])

        for item in pending:
            if running_count >= max_concurrent:
                break
            
            self.start_worker_for_item(item)
            running_count += 1

    def start_worker_for_item(self, item):
        item["status"] = "Downloading"
        self.update_queue_item_ui(item["id"])

        worker = DownloadWorker(item["id"], item["url"], item["options"])
        worker.progress.connect(self.on_download_progress)
        worker.finished.connect(self.on_download_finished)
        worker.error.connect(self.on_download_error)
        
        item["worker"] = worker
        self.active_workers[item["id"]] = worker
        worker.start()

    @Slot(dict)
    def on_download_progress(self, progress_info):
        item_id = progress_info["item_id"]
        for item in self.active_queue:
            if item["id"] == item_id:
                item["progress"] = progress_info["percent"]
                item["speed"] = progress_info["speed"]
                item["eta"] = progress_info["eta"]
                item["status"] = progress_info["status"]
                self.update_queue_item_ui(item_id)
                
                # Update global progress bar
                self.update_global_progress()
                break

    @Slot(str)
    def on_download_finished(self, filepath):
        # Identify finished item
        sender_thread = self.sender()
        item_id = None
        for i_id, w in list(self.active_workers.items()):
            if w == sender_thread:
                item_id = i_id
                break

        if not item_id:
            return

        # Update item status in queue
        finished_item = None
        for item in self.active_queue:
            if item["id"] == item_id:
                item["status"] = "Completed"
                item["progress"] = 100.0
                finished_item = item
                self.update_queue_item_ui(item_id)
                break

        # Record in history
        if finished_item:
            self.history_mgr.add_record(
                title=finished_item["title"],
                url=finished_item["url"],
                file_path=filepath,
                file_size="Auto",
                duration=finished_item["duration"],
                status="Completed"
            )
            self.load_history_list()
            Logger().log_info(f"Download complete for: {finished_item['title']} Saved to: {filepath}")

            # Show native Windows non-blocking tray/toast notification
            if os.path.exists(filepath):
                filename = os.path.basename(filepath)
                saved_dir = os.path.dirname(filepath)
                msg_body = f"Video Name:\n{filename}\n\nSaved To:\n{saved_dir}"
            else:
                msg_body = f"{finished_item['title']}\n\n{filepath}"

            self.tray_icon.showMessage(
                "✅ Download Complete",
                msg_body,
                QSystemTrayIcon.MessageIcon.Information,
                5000
            )

        # Clean up worker
        if item_id in self.active_workers:
            del self.active_workers[item_id]

        # Trigger next item in queue
        self.trigger_downloads()
        self.update_global_progress()

    @Slot(str)
    def on_download_error(self, err_msg):
        sender_thread = self.sender()
        item_id = None
        for i_id, w in list(self.active_workers.items()):
            if w == sender_thread:
                item_id = i_id
                break

        if not item_id:
            return

        # Update item status
        for item in self.active_queue:
            if item["id"] == item_id:
                item["status"] = "Failed"
                self.update_queue_item_ui(item_id)
                self.tray_icon.showMessage(
                    "❌ Download Failed",
                    f"Video Name:\n{item['title']}\n\nDetails:\n{err_msg}",
                    QSystemTrayIcon.MessageIcon.Critical,
                    6000
                )
                break

        if item_id in self.active_workers:
            del self.active_workers[item_id]

        # Trigger next item in queue
        self.trigger_downloads()
        self.update_global_progress()

    # Cancel selected items from active queue
    def cancel_selected_queue(self):
        selected = self.queue_list.currentItem()
        if not selected:
            QMessageBox.warning(self, "Select Item", "Please click on an active item from the queue list to cancel.")
            return

        item_id = selected.data(Qt.UserRole)
        for item in self.active_queue:
            if item["id"] == item_id:
                if item["status"] == "Downloading" and item_id in self.active_workers:
                    self.active_workers[item_id].cancel()
                
                item["status"] = "Cancelled"
                self.update_queue_item_ui(item_id)
                Logger().log_info(f"Cancelled queue item: {item['title']}")
                break

    # Clean completed or cancelled items
    def clear_completed_queue(self):
        self.active_queue = [item for item in self.active_queue if item["status"] not in ["Completed", "Cancelled", "Failed"]]
        self.queue_list.clear()
        for item in self.active_queue:
            self.add_queue_item_to_list(item)
        self.update_global_progress()

    # UI updates for items
    def update_queue_item_ui(self, item_id):
        for idx in range(self.queue_list.count()):
            list_item = self.queue_list.item(idx)
            if list_item.data(Qt.UserRole) == item_id:
                for item in self.active_queue:
                    if item["id"] == item_id:
                        lbl = f"{item['title']}\n🚀 {item['status']} | Progress: {item['progress']:.1f}% | Speed: {item['speed']} | ETA: {item['eta']}"
                        list_item.setText(lbl)
                        break

    def update_global_progress(self):
        downloading = [item for item in self.active_queue if item["status"] == "Downloading"]
        if not downloading:
            self.global_progress.setValue(0)
            self.status_lbl.setText("Status: Idle")
            return

        total_pct = sum(item["progress"] for item in downloading)
        avg_pct = total_pct / len(downloading)
        self.global_progress.setValue(int(avg_pct))
        
        active_titles = ", ".join([item["title"][:20] + "..." for item in downloading])
        self.status_lbl.setText(f"Status: Downloading ({len(downloading)}): {active_titles}")

    # History Panel handlers
    def load_history_list(self):
        self.history_list.clear()
        history = self.history_mgr.get_history()
        for record in history:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, record["file_path"])
            label = f"📁 {record['title']} - Completed on {record['date']}\nSaved to: {record['file_path']}"
            item.setText(label)
            self.history_list.addItem(item)

    def open_history_file(self, item):
        file_path = item.data(Qt.UserRole)
        if file_path and os.path.exists(file_path):
            try:
                # Open the downloaded file or parent folder on Windows/Mac/Linux
                if sys.platform == 'win32':
                    os.startfile(file_path)
                elif sys.platform == 'darwin':
                    import subprocess
                    subprocess.call(["open", file_path])
                else:
                    import subprocess
                    subprocess.call(["xdg-open", file_path])
            except Exception as e:
                QMessageBox.warning(self, "Failed to Open", f"Cannot open file: {file_path}. Details: {str(e)}")
        else:
            # Try to open the parent downloads folder instead
            parent_folder = self.settings.get("download_folder")
            if os.path.exists(parent_folder):
                try:
                    if sys.platform == 'win32':
                        os.startfile(parent_folder)
                    else:
                        webbrowser.open(parent_folder)
                except Exception:
                    pass
            else:
                QMessageBox.warning(self, "File Missing", "The file no longer exists at the downloaded destination path.")

    def clear_history(self):
        self.history_mgr.clear_history()
        self.load_history_list()

    # System Logs Panel handlers
    def refresh_logs_tab(self):
        logs = Logger().get_logs()
        self.logs_text.setPlainText(logs)

    def export_log_file(self):
        save_path, _ = QFileDialog.getSaveFileName(self, "Export Log File", "zarek_downloader_export.log", "Log Files (*.log)")
        if save_path:
            success = Logger().export_logs(save_path)
            if success:
                QMessageBox.information(self, "Success", f"Logs exported successfully to: {save_path}")
            else:
                QMessageBox.warning(self, "Failed", "Could not export logs.")

    # AI Studio UI Creation and Event Slots
    def setup_ai_studio_tab(self):
        ai_widget = QWidget()
        ai_layout = QVBoxLayout(ai_widget)

        # Top URL input bar
        url_group = QGroupBox("Target Video")
        url_layout = QHBoxLayout(url_group)
        
        self.ai_url_input = QLineEdit()
        self.ai_url_input.setPlaceholderText("Paste YouTube video URL here (e.g. https://www.youtube.com/watch?v=...)")
        
        self.ai_analyze_btn = QPushButton("Fetch & Optimize SEO")
        self.ai_analyze_btn.clicked.connect(self.run_ai_optimization)
        
        url_layout.addWidget(QLabel("Video URL:"))
        url_layout.addWidget(self.ai_url_input)
        url_layout.addWidget(self.ai_analyze_btn)
        
        ai_layout.addWidget(url_group)

        # Status Label / Loader
        self.ai_status_lbl = QLabel("Ready. Enter a YouTube URL and click Fetch & Optimize SEO.")
        self.ai_status_lbl.setStyleSheet("color: #94a3b8; font-style: italic;")
        self.ai_status_lbl.setAlignment(Qt.AlignCenter)
        ai_layout.addWidget(self.ai_status_lbl)

        # Output Tab Widget
        self.ai_output_tabs = QTabWidget()
        self.ai_output_tabs.setEnabled(False)  # Disabled until we have results
        
        # 1. Titles Tab
        titles_widget = QWidget()
        titles_layout = QVBoxLayout(titles_widget)
        self.ai_titles_text = QTextEdit()
        self.ai_titles_text.setReadOnly(True)
        self.copy_titles_btn = QPushButton("Copy Titles to Clipboard")
        self.copy_titles_btn.clicked.connect(lambda: self.copy_to_clipboard(self.ai_titles_text.toPlainText()))
        titles_layout.addWidget(self.ai_titles_text)
        titles_layout.addWidget(self.copy_titles_btn)
        self.ai_output_tabs.addTab(titles_widget, "Optimized Titles")

        # 2. Description Tab
        desc_widget = QWidget()
        desc_layout = QVBoxLayout(desc_widget)
        self.ai_desc_text = QTextEdit()
        self.ai_desc_text.setReadOnly(True)
        self.copy_desc_btn = QPushButton("Copy Description to Clipboard")
        self.copy_desc_btn.clicked.connect(lambda: self.copy_to_clipboard(self.ai_desc_text.toPlainText()))
        desc_layout.addWidget(self.ai_desc_text)
        desc_layout.addWidget(self.copy_desc_btn)
        self.ai_output_tabs.addTab(desc_widget, "SEO Description")

        # 3. Tags & Keywords Tab
        tags_widget = QWidget()
        tags_layout = QVBoxLayout(tags_widget)
        
        keywords_lbl = QLabel("Primary, Secondary, and Long-Tail Keywords:")
        keywords_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.ai_keywords_text = QTextEdit()
        self.ai_keywords_text.setReadOnly(True)
        self.ai_keywords_text.setMaximumHeight(150)
        
        tags_lbl = QLabel("YouTube Upload Tags (Comma-Separated):")
        tags_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.ai_tags_text = QTextEdit()
        self.ai_tags_text.setReadOnly(True)
        self.ai_tags_text.setMaximumHeight(100)
        
        self.copy_tags_btn = QPushButton("Copy Tags to Clipboard")
        self.copy_tags_btn.clicked.connect(lambda: self.copy_to_clipboard(self.ai_tags_text.toPlainText()))
        
        tags_layout.addWidget(keywords_lbl)
        tags_layout.addWidget(self.ai_keywords_text)
        tags_layout.addWidget(tags_lbl)
        tags_layout.addWidget(self.ai_tags_text)
        tags_layout.addWidget(self.copy_tags_btn)
        self.ai_output_tabs.addTab(tags_widget, "Keywords & Tags")

        # 4. Hashtags & Thumbnail Text Tab
        hash_widget = QWidget()
        hash_layout = QVBoxLayout(hash_widget)
        
        hash_lbl = QLabel("Recommended Hashtags (15-20):")
        hash_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.ai_hashtags_text = QTextEdit()
        self.ai_hashtags_text.setReadOnly(True)
        self.ai_hashtags_text.setMaximumHeight(120)
        
        thumb_lbl = QLabel("Thumbnail Graphic Text Ideas (10 ideas):")
        thumb_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.ai_thumbnail_text = QTextEdit()
        self.ai_thumbnail_text.setReadOnly(True)
        
        self.copy_hash_btn = QPushButton("Copy Hashtags & Thumb Ideas")
        self.copy_hash_btn.clicked.connect(lambda: self.copy_to_clipboard(f"Hashtags:\n{self.ai_hashtags_text.toPlainText()}\n\nThumbnail Ideas:\n{self.ai_thumbnail_text.toPlainText()}"))
        
        hash_layout.addWidget(hash_lbl)
        hash_layout.addWidget(self.ai_hashtags_text)
        hash_layout.addWidget(thumb_lbl)
        hash_layout.addWidget(self.ai_thumbnail_text)
        hash_layout.addWidget(self.copy_hash_btn)
        self.ai_output_tabs.addTab(hash_widget, "Hashtags & Thumb Ideas")

        # 5. SEO Audit Tab
        seo_widget = QWidget()
        seo_layout = QVBoxLayout(seo_widget)
        
        score_header_layout = QHBoxLayout()
        self.ai_score_badge = QLabel("SEO Score: --")
        self.ai_score_badge.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.ai_score_badge.setStyleSheet("color: #10b981; border: 2px solid #10b981; border-radius: 6px; padding: 10px; background-color: #064e3b;")
        self.ai_score_badge.setAlignment(Qt.AlignCenter)
        
        self.ai_metrics_lbl = QLabel("Keyword Quality: --  |  CTR Potential: --")
        self.ai_metrics_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
        
        score_header_layout.addWidget(self.ai_score_badge)
        score_header_layout.addWidget(self.ai_metrics_lbl)
        seo_layout.addLayout(score_header_layout)
        
        seo_layout.addWidget(QLabel("Actionable Optimization Suggestions:"))
        self.ai_suggestions_text = QTextEdit()
        self.ai_suggestions_text.setReadOnly(True)
        seo_layout.addWidget(self.ai_suggestions_text)
        
        self.ai_output_tabs.addTab(seo_widget, "SEO Score & Audit")

        ai_layout.addWidget(self.ai_output_tabs)
        return ai_widget

    def run_ai_optimization(self):
        url = self.ai_url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Input Required", "Please enter a YouTube video URL first.")
            return

        api_key = self.settings.get_api_key()
        if not api_key:
            QMessageBox.warning(self, "API Key Required", "Please enter your Gemini API Key in Settings to use the AI Studio.")
            return

        # Disable button during execution
        self.ai_analyze_btn.setEnabled(False)
        self.ai_status_lbl.setText("Starting analysis...")
        self.ai_output_tabs.setEnabled(False)

        # Clear previous outputs
        self.ai_titles_text.clear()
        self.ai_desc_text.clear()
        self.ai_keywords_text.clear()
        self.ai_tags_text.clear()
        self.ai_hashtags_text.clear()
        self.ai_thumbnail_text.clear()
        self.ai_suggestions_text.clear()
        self.ai_score_badge.setText("SEO Score: --")
        self.ai_metrics_lbl.setText("Keyword Quality: --  |  CTR Potential: --")

        # Start background thread
        self.ai_worker = AIStudioWorker(url, api_key)
        self.ai_worker.status_update.connect(self.on_ai_status_update)
        self.ai_worker.finished.connect(self.on_ai_finished)
        self.ai_worker.error.connect(self.on_ai_error)
        self.ai_worker.start()

    @Slot(str)
    def on_ai_status_update(self, msg):
        self.ai_status_lbl.setText(msg)

    @Slot(dict)
    def on_ai_finished(self, data):
        self.ai_analyze_btn.setEnabled(True)
        
        # Check for refusal or restriction error from AI
        if "error" in data:
            self.ai_status_lbl.setText("Analysis failed / Refused by assistant.")
            QMessageBox.warning(self, "AI Assistant Refusal", data["error"])
            return

        self.ai_status_lbl.setText("Analysis complete!")
        self.ai_output_tabs.setEnabled(True)

        # Populate outputs
        # 1. Titles
        titles = data.get("titles", [])
        titles_formatted = "\n".join([f"{i+1}. {title}" for i, title in enumerate(titles)])
        self.ai_titles_text.setPlainText(titles_formatted)

        # 2. Description
        self.ai_desc_text.setPlainText(data.get("description", ""))

        # 3. Keywords & Tags
        kw_data = data.get("keywords", {})
        kw_formatted = (
            f"PRIMARY KEYWORDS:\n" + ", ".join(kw_data.get("primary", [])) + "\n\n"
            f"SECONDARY KEYWORDS:\n" + ", ".join(kw_data.get("secondary", [])) + "\n\n"
            f"LONG-TAIL KEYWORDS / QUERIES:\n" + ", ".join(kw_data.get("long_tail", []))
        )
        self.ai_keywords_text.setPlainText(kw_formatted)
        
        # Tags can be string or list
        tags_raw = data.get("tags", "")
        if isinstance(tags_raw, list):
            tags_raw = ", ".join(tags_raw)
        self.ai_tags_text.setPlainText(tags_raw)

        # 4. Hashtags & Thumbnail Ideas
        hashtags = data.get("hashtags", [])
        self.ai_hashtags_text.setPlainText(" ".join(hashtags))

        thumb_ideas = data.get("thumbnail_text_ideas", [])
        thumb_formatted = "\n".join([f"• {idea}" for idea in thumb_ideas])
        self.ai_thumbnail_text.setPlainText(thumb_formatted)

        # 5. SEO Score & Suggestions
        seo_data = data.get("seo_score", {})
        score = seo_data.get("score", 0)
        self.ai_score_badge.setText(f"SEO Score: {score}/100")
        
        # Dynamically color the score badge
        if score >= 80:
            self.ai_score_badge.setStyleSheet("color: #10b981; border: 2px solid #10b981; border-radius: 6px; padding: 10px; background-color: #064e3b;")
        elif score >= 50:
            self.ai_score_badge.setStyleSheet("color: #f59e0b; border: 2px solid #f59e0b; border-radius: 6px; padding: 10px; background-color: #78350f;")
        else:
            self.ai_score_badge.setStyleSheet("color: #ef4444; border: 2px solid #ef4444; border-radius: 6px; padding: 10px; background-color: #7f1d1d;")
            
        self.ai_metrics_lbl.setText(
            f"Keyword Quality: {seo_data.get('keyword_quality', 'N/A')}  |  "
            f"CTR Potential: {seo_data.get('ctr_potential', 'N/A')}"
        )

        suggestions = seo_data.get("suggestions", [])
        sug_formatted = "\n".join([f"✔ {s}" for s in suggestions])
        self.ai_suggestions_text.setPlainText(sug_formatted)

    @Slot(str)
    def on_ai_error(self, err_msg):
        self.ai_analyze_btn.setEnabled(True)
        self.ai_status_lbl.setText("Analysis failed.")
        QMessageBox.critical(self, "AI Studio Error", f"An error occurred during SEO optimization:\n\n{err_msg}")

    def copy_to_clipboard(self, text):
        if not text:
            return
        QApplication.clipboard().setText(text)
        self.statusBar().showMessage("Copied to clipboard successfully!", 2000)


def main():
    app = QApplication(sys.argv)
    
    # Pre-check auto-update yt-dlp setup (graceful logging)
    settings = SettingsManager()
    if settings.get("auto_update_ytdlp"):
        Logger().log_info("Starting auto-update check for yt-dlp background handler...")

    window = ZarekDownloaderWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
