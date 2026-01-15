# Disney PhotoPass Downloader

[中文](README.md)

A desktop application for downloading purchased photos from Shanghai Disney Resort PhotoPass.

## Features

- Login to Disney PhotoPass via built-in browser
- Automatically fetch all purchased photos
- Selectively download photos from specific PhotoPass cards
- Progress display during download
- Bilingual interface (Chinese/English)

## System Requirements

- Windows 10/11

## Download and Installation

### Recommended: Download Executable

1. Go to the [Releases page](https://github.com/yubingjiaocn/disney-photo-fetch/releases)
2. Download the latest `DisneyPhotoPass.exe`
3. Double-click to run

### For Developers: Run from Source

To run from source or contribute to development:

1. Clone or download this repository

2. Create virtual environment and install dependencies:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

3. Run the application:
```bash
python app/main.py
```
Or double-click `run.bat`

### Build Executable Yourself

1. Ensure dependencies are installed (see above)

2. Run the build script:
```bash
build.bat
```

3. The executable will be generated at `dist\DisneyPhotoPass.exe`

## How to Use

1. Launch the application and click "Login to Disney PhotoPass"
2. Login with your phone number and password in the browser window
3. After successful login, the app will automatically fetch your PhotoPass cards
4. Select the cards you want to download (all selected by default)
5. Click "Download Photos" to start downloading
6. Photos will be saved to the `downloads` folder in the same directory as the application

## Project Structure

```
disney-photo-fetch/
├── app/
│   ├── main.py              # Main application entry
│   ├── downloader.py        # Download logic
│   ├── login_window.py      # Login window
│   ├── login_subprocess.py  # Login subprocess
│   └── i18n.py              # Internationalization
├── assets/
│   └── icon.ico             # Application icon
├── requirements.txt         # Python dependencies
├── build.bat               # Windows build script
├── build.sh                # Linux/Mac build script
└── run.bat                 # Windows run script
```

## Tech Stack

- [Flet](https://flet.dev/) - Cross-platform GUI framework
- [PyWebView](https://pywebview.flowrl.com/) - Embedded browser
- [httpx](https://www.python-httpx.org/) - HTTP client

## License

This project is licensed under the [MIT-0 License](LICENSE).

## Privacy

All data is processed locally on your device and communicates directly with Disney's servers. No data is ever sent to the developer or any third party. See [Privacy Policy](PRIVACY.md) for details.

## Disclaimer

See [DISCLAIMER.md](DISCLAIMER.md).

This software is not affiliated with, endorsed by, or connected to The Walt Disney Company or Shanghai Disney Resort. "Disney", "PhotoPass", and related marks are registered trademarks of The Walt Disney Company. This software is intended solely for personal use to download photos that you have already purchased.
