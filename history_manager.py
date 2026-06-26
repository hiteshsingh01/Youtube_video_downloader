import os
import json
import datetime
from logger import Logger

class HistoryManager:
    _instance = None
    _history_file = "history.json"

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(HistoryManager, cls).__new__(cls, *args, **kwargs)
            cls._instance._load_history()
        return cls._instance

    def _load_history(self):
        self.history = []
        if os.path.exists(self._history_file):
            try:
                with open(self._history_file, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
                Logger().log_info(f"Loaded {len(self.history)} download history records.")
            except Exception as e:
                Logger().log_error("Failed to load history from JSON", e)

    def add_record(self, title: str, url: str, file_path: str, file_size: str, duration: str, status: str = "Completed"):
        record = {
            "id": datetime.datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "title": title,
            "url": url,
            "file_path": file_path,
            "file_size": file_size,
            "duration": duration,
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": status # "Completed", "Failed", "Cancelled"
        }
        self.history.insert(0, record) # Newest first
        self._save_history()
        return record

    def remove_record(self, record_id: str):
        self.history = [r for r in self.history if r["id"] != record_id]
        self._save_history()

    def clear_history(self):
        self.history = []
        self._save_history()

    def get_history(self):
        return self.history

    def _save_history(self):
        try:
            with open(self._history_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=4)
        except Exception as e:
            Logger().log_error("Failed to save history to JSON", e)
