import os
import datetime
import logging

class Logger:
    _instance = None
    _log_file = "zarek_downloader.log"

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(Logger, cls).__new__(cls, *args, **kwargs)
            cls._instance._setup_logger()
        return cls._instance

    def _setup_logger(self):
        self.logger = logging.getLogger("ZarekDownloader")
        self.logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        if self.logger.handlers:
            self.logger.handlers.clear()

        # File Handler
        try:
            file_handler = logging.FileHandler(self._log_file, encoding="utf-8")
            file_formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
        except Exception:
            pass

        # Console Handler
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)

    def log_info(self, message: str):
        self.logger.info(message)

    def log_warning(self, message: str):
        self.logger.warning(message)

    def log_error(self, message: str, exception: Exception = None):
        if exception:
            self.logger.error(f"{message} | Exception: {str(exception)}")
        else:
            self.logger.error(message)

    def get_logs(self) -> str:
        if os.path.exists(self._log_file):
            try:
                with open(self._log_file, "r", encoding="utf-8") as f:
                    return f.read()
            except Exception as e:
                return f"Failed to read logs: {str(e)}"
        return "No logs recorded yet."

    def clear_logs(self):
        if os.path.exists(self._log_file):
            try:
                with open(self._log_file, "w", encoding="utf-8") as f:
                    f.write("")
            except Exception:
                pass

    def export_logs(self, target_path: str) -> bool:
        if os.path.exists(self._log_file):
            try:
                import shutil
                shutil.copy(self._log_file, target_path)
                return True
            except Exception as e:
                self.log_error(f"Failed to export logs to {target_path}", e)
                return False
        return False
