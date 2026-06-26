# ⚡ Zarek Downloader (Windows Desktop Version)

A high-performance, multithreaded media and video downloader for Windows built with Python 3.12+, **PySide6 (Qt)**, and **yt-dlp**.

This desktop client delivers a clean, responsive, IDM-like experience tailored specifically for YouTube streams, playlists, shorts, subtitles, metadata, and high-fidelity audios.

---

## Key Features

1. **High Resolution Downloads & Merging**: Automatically pulls the highest native video stream (e.g., 2160p60 4K, 1440p, 1080p60) and merges it with the best available audio codec using FFmpeg to generate optimized MP4 files.
2. **Flexible Formats**:
   - Download complete video & audio formats.
   - Download audio-only (automatic conversion to 320kbps MP3).
   - Download cover thumbnails only.
   - Download subtitles only (with option to embed in video streams).
   - Save full JSON metadata payloads.
3. **Queue & Multi-Threading**: Queue multiple downloads, pause, resume, cancel, or retry. The entire execution runs asynchronously on background threads to ensure the UI remains fast and responsive.
4. **Drag & Drop support**: Drag link strings directly into the window to initiate instant metadata scans.
5. **Theme Switching**: Supports toggleable Light and Dark visual styles.
6. **Advanced Options**: Custom naming structures (`%(title)s.%(ext)s`), proxy connection strings, and secure cookie loading from popular local browsers (Chrome, Edge, Firefox) to bypass age-restrictions.

---

## 🛠️ Installation and Setup

### Prerequisite 1: Python
Install **Python 3.12 or higher** on your Windows system. Ensure you check the option **"Add python.exe to PATH"** during setup.

### Prerequisite 2: FFmpeg (Crucial for 1080p+ Merges)
Most high-resolution YouTube video streams (DASH) split video and audio. To merge them:
1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html) (or use `winget install Gyan.FFmpeg`).
2. Add the `bin/` directory containing `ffmpeg.exe` to your Windows **System Environment Variables (PATH)**.

---

## 🚀 Running the App

1. Open a Command Prompt (cmd) inside this `python_app` folder.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

---

## 📦 Compiling to a Single Standalone Windows EXE

To distribute the app as a single `.exe` file that runs without requiring Python installed:

1. Double-click the included automation script **`build_exe.bat`** OR run the following manually in cmd:
   ```bash
   pip install pyinstaller
   --clean --name="Zarek_Downloader" --add-data "requirements.txt;." main.py
   ```
2. Once complete, find your executable at:
   `[this-folder]/dist/Zarek_Downloader.exe`
