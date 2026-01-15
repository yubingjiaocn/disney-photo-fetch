@echo off
echo ============================================
echo Building Disney PhotoPass Downloader (DEBUG)
echo ============================================
echo.
echo This build shows a debug console window to help
echo troubleshoot any startup or runtime errors.
echo.

call venv\Scripts\activate.bat

REM Install PyInstaller if not already installed
pip install pyinstaller

echo.
echo Building debug executable with flet pack...
echo.

flet pack app\main.py ^
    --name "DisneyPhotoPass-Debug" ^
    --icon assets\icon.ico ^
    --add-data "assets;assets" ^
    --hidden-import httpx ^
    --hidden-import httpx._transports ^
    --hidden-import httpx._transports.default ^
    --hidden-import anyio ^
    --hidden-import anyio._backends ^
    --hidden-import anyio._backends._asyncio ^
    --hidden-import webview ^
    --hidden-import clr ^
    --debug-console ^
    --product-name "Disney PhotoPass Downloader (Debug)" ^
    --product-version "1.0.0"

echo.
echo ============================================
if exist dist\DisneyPhotoPass-Debug.exe (
    echo Debug build successful!
    echo Executable: dist\DisneyPhotoPass-Debug.exe
    echo.
    echo Run this exe to see any error messages in
    echo the console window.
) else (
    echo Build may have failed. Check output above.
)
echo ============================================
pause
