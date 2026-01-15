@echo off
echo ============================================
echo Building Disney PhotoPass Downloader .exe
echo ============================================
echo.

call venv\Scripts\activate.bat

REM Install PyInstaller if not already installed
pip install pyinstaller

echo.
echo Building executable with flet pack...
echo (This properly handles all Flet dependencies)
echo.

flet pack app\main.py ^
    --name "DisneyPhotoPass" ^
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
    --product-name "Disney PhotoPass Downloader" ^
    --file-description "Download your purchased photos from Shanghai Disney" ^
    --product-version "1.0.0" ^
    --company-name "Disney PhotoPass Downloader"

echo.
echo ============================================
if exist dist\DisneyPhotoPass.exe (
    echo Build successful!
    echo Executable: dist\DisneyPhotoPass.exe
) else (
    echo Build may have failed. Check output above.
)
echo ============================================
pause
