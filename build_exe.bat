@echo off
echo =======================================================
echo         Zarek Downloader - Windows Build Script
echo =======================================================
echo.
echo [1/4] Checking python environment...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in system PATH!
    echo Please download and install Python 3.12+ from python.org.
    pause
    exit /b
)

echo [2/4] Installing dependencies from requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [WARNING] Failed to install requirements. Retrying packages individually...
    pip install PySide6 yt-dlp Pillow requests pyinstaller
) else (
    pip install pyinstaller
)

echo.
echo [3/4] Compiling Python scripts to Windows Executable via PyInstaller...
echo Packing all components (main, downloader, settings, history, logger)...
pyinstaller --noconsole --onefile --clean --name="Zarek_Downloader" --add-data "requirements.txt;." main.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] PyInstaller compilation failed.
    pause
    exit /b
)

echo.
echo [4/4] Success! Your standalone executable is located in:
echo         [workspace]/dist/Zarek_Downloader.exe
echo.
echo You can run this file directly on any Windows 10/11 system.
echo Make sure you have FFmpeg installed in your system PATH to merge high resolutions.
echo.
pause
