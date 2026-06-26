import os
import json
from logger import Logger

class SettingsManager:
    _instance = None
    _config_file = "settings.json"

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(SettingsManager, cls).__new__(cls, *args, **kwargs)
            cls._instance._load_settings()
        return cls._instance

    def _load_settings(self):
        default_folder = os.path.join(os.path.expanduser("~"), "Downloads", "ZarekDownloader")
        self.defaults = {
            "download_folder": default_folder,
            "max_simultaneous": 3,
            "theme": "Dark",
            "preferred_format": "MP4 (Video + Audio)", # "MP4 (Video + Audio)", "MP3 (Audio Only)", "MKV (Video + Audio)", "M4A"
            "preferred_quality": "Best Available", # "Best Available", "2160p (4K)", "1440p (2K)", "1080p", "720p", "480p", "360p"
            "auto_update_ytdlp": True,
            "auto_update_ffmpeg": False,
            "proxy": "",
            "cookies_file_path": "",
            "browser_cookies_source": "None", # "None", "Chrome", "Firefox", "Edge"
            "naming_template": "%(title)s.%(ext)s", # "%(title)s.%(ext)s", "%(uploader)s - %(title)s.%(ext)s"
            "embed_subtitles": True,
            "embed_metadata": True,
            "sponsorblock": False,
            "ffmpeg_path": "",
            "gemini_api_key": ""
        }
        self.settings = dict(self.defaults)

        if os.path.exists(self._config_file):
            try:
                with open(self._config_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    for k, v in loaded.items():
                        if k in self.settings:
                            self.settings[k] = v
                Logger().log_info("Settings loaded successfully.")
            except Exception as e:
                Logger().log_error("Failed to load settings from JSON", e)

        # Ensure download folder directory exists
        try:
            os.makedirs(self.settings["download_folder"], exist_ok=True)
        except Exception:
            pass

    def get(self, key: str):
        return self.settings.get(key, self.defaults.get(key))

    def get_api_key(self) -> str:
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            return api_key.strip()
        return self.get("gemini_api_key") or ""

    def set(self, key: str, value):
        self.settings[key] = value
        self.save()

    def save(self):
        try:
            with open(self._config_file, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4)
            Logger().log_info("Settings saved successfully.")
        except Exception as e:
            Logger().log_error("Failed to save settings to JSON", e)

    def reset(self):
        self.settings = dict(self.defaults)
        self.save()
