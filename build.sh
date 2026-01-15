#!/bin/bash
echo "============================================"
echo "Building Disney PhotoPass Downloader"
echo "============================================"
echo

# Activate virtual environment
source venv/bin/activate

echo
echo "Building executable with flet pack..."
echo "(This properly handles all Flet dependencies)"
echo

# Detect OS for correct icon format
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS - would need .icns format, use png for now
    flet pack app/main.py \
        --name "DisneyPhotoPass" \
        --icon assets/icon.png \
        --add-data "assets:assets" \
        --product-name "Disney PhotoPass Downloader" \
        --product-version "1.0.0"
else
    # Linux
    flet pack app/main.py \
        --name "DisneyPhotoPass" \
        --icon assets/icon.png \
        --add-data "assets:assets" \
        --product-name "Disney PhotoPass Downloader" \
        --product-version "1.0.0"
fi

echo
echo "============================================"
if [ -f "dist/DisneyPhotoPass" ] || [ -f "dist/DisneyPhotoPass.exe" ] || [ -d "dist/DisneyPhotoPass.app" ]; then
    echo "Build successful!"
    echo "Executable: dist/DisneyPhotoPass"
else
    echo "Build may have failed. Check output above."
fi
echo "============================================"
