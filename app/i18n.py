"""
Internationalization (i18n) support for Disney PhotoPass Downloader
Supports Chinese (Simplified) and English
"""

from typing import Dict

# Language codes
LANG_EN = "en"
LANG_ZH = "zh"

# All translatable strings
STRINGS: Dict[str, Dict[str, str]] = {
    # App title and subtitle
    "app_title": {
        "en": "Disney PhotoPass Downloader",
        "zh": "迪士尼乐拍通下载器",
    },
    "app_subtitle": {
        "en": "Download your purchased photos from Shanghai Disney",
        "zh": "下载您在上海迪士尼乐园购买的照片",
    },

    # Download location section
    "download_location": {
        "en": "Download Location",
        "zh": "下载位置",
    },
    "select_folder": {
        "en": "Select Folder",
        "zh": "选择文件夹",
    },
    "no_folder_selected": {
        "en": "No folder selected",
        "zh": "未选择文件夹",
    },

    # Authentication section
    "authentication": {
        "en": "Authentication",
        "zh": "账号登录",
    },
    "login_button": {
        "en": "Login to Disney PhotoPass",
        "zh": "登录迪士尼乐拍通",
    },
    "relogin_button": {
        "en": "Re-login",
        "zh": "重新登录",
    },
    "enter_token_manually": {
        "en": "Enter token manually",
        "zh": "手动输入令牌",
    },
    "not_logged_in": {
        "en": "Not logged in",
        "zh": "未登录",
    },
    "opening_login": {
        "en": "Opening login window...",
        "zh": "正在打开登录窗口...",
    },
    "logged_in_fetching": {
        "en": "Logged in! Fetching cards...",
        "zh": "登录成功！正在获取乐拍通卡...",
    },
    "logged_in_found_cards": {
        "en": "Logged in! Found {count} card(s)",
        "zh": "登录成功！找到 {count} 张乐拍通卡",
    },
    "logged_in_no_cards": {
        "en": "Logged in but no cards found",
        "zh": "登录成功，但未找到乐拍通卡",
    },
    "login_cancelled": {
        "en": "Login cancelled",
        "zh": "登录已取消",
    },
    "login_error": {
        "en": "Error: {error}",
        "zh": "错误：{error}",
    },

    # Manual token dialog
    "enter_token_title": {
        "en": "Enter Token Manually",
        "zh": "手动输入令牌",
    },
    "token_instructions": {
        "en": "To get your token:\n1. Login at magicalphotos.cn\n2. Open Developer Tools (F12)\n3. Go to Network tab\n4. Find Authorization header\n5. Copy the token after 'Bearer '",
        "zh": "获取令牌步骤：\n1. 在 magicalphotos.cn 登录\n2. 打开开发者工具 (F12)\n3. 切换到 Network 标签\n4. 找到 Authorization 请求头\n5. 复制 'Bearer ' 后面的内容",
    },
    "access_token": {
        "en": "Access Token",
        "zh": "访问令牌",
    },
    "paste_token_hint": {
        "en": "Paste your token here...",
        "zh": "在此粘贴令牌...",
    },
    "cancel": {
        "en": "Cancel",
        "zh": "取消",
    },
    "submit": {
        "en": "Submit",
        "zh": "确定",
    },
    "token_entered_manually": {
        "en": "Token entered manually",
        "zh": "已手动输入令牌",
    },

    # PhotoPass cards section
    "photopass_cards": {
        "en": "PhotoPass Cards",
        "zh": "乐拍通卡",
    },
    "select_all": {
        "en": "Select All",
        "zh": "全选",
    },
    "deselect_all": {
        "en": "Deselect All",
        "zh": "取消全选",
    },
    "card_info": {
        "en": "{code} ({date}) - {count} photos",
        "zh": "{code} ({date}) - {count} 张照片",
    },

    # Download section
    "download": {
        "en": "Download",
        "zh": "下载",
    },
    "download_photos": {
        "en": "Download Photos",
        "zh": "下载照片",
    },
    "download_n_photos": {
        "en": "Download {count} Photos",
        "zh": "下载 {count} 张照片",
    },
    "ready": {
        "en": "Ready",
        "zh": "就绪",
    },
    "ready_to_download": {
        "en": "Ready to download",
        "zh": "准备下载",
    },

    # Progress messages
    "fetching_cards": {
        "en": "Fetching cards...",
        "zh": "正在获取乐拍通卡...",
    },
    "scanning_album": {
        "en": "Scanning album {date}...",
        "zh": "正在扫描相册 {date}...",
    },
    "fetching_code": {
        "en": "Fetching {code}...",
        "zh": "正在获取 {code}...",
    },
    "starting_download": {
        "en": "Starting download...",
        "zh": "正在开始下载...",
    },
    "downloading": {
        "en": "Downloading...",
        "zh": "正在下载...",
    },
    "photos_progress": {
        "en": "{current} / {total} photos",
        "zh": "{current} / {total} 张照片",
    },
    "current_file": {
        "en": "Current: {filename}",
        "zh": "当前：{filename}",
    },
    "download_complete": {
        "en": "Complete! Downloaded {downloaded} of {total} photos.",
        "zh": "完成！已下载 {downloaded}/{total} 张照片。",
    },
    "error": {
        "en": "Error",
        "zh": "错误",
    },
    "error_fetching_cards": {
        "en": "Error fetching cards: {error}",
        "zh": "获取乐拍通卡出错：{error}",
    },

    # Downloader messages
    "fetching_album_list": {
        "en": "Fetching album list...",
        "zh": "正在获取相册列表...",
    },
    "found_albums": {
        "en": "Found {count} album date(s)",
        "zh": "找到 {count} 个相册日期",
    },
    "validating_token": {
        "en": "Validating token...",
        "zh": "正在验证令牌...",
    },
    "no_albums_found": {
        "en": "No albums found.",
        "zh": "未找到相册。",
    },
    "scanning_album_progress": {
        "en": "Scanning album {current}/{total}: {date}",
        "zh": "正在扫描相册 {current}/{total}：{date}",
    },
    "found_photos_to_download": {
        "en": "Found {count} purchased photos to download",
        "zh": "找到 {count} 张已购买的照片待下载",
    },
    "no_purchased_photos": {
        "en": "No purchased photos found.",
        "zh": "未找到已购买的照片。",
    },
    "downloading_photos": {
        "en": "Downloading {count} photos...",
        "zh": "正在下载 {count} 张照片...",
    },

    # Language selector
    "language": {
        "en": "Language",
        "zh": "语言",
    },
}


class I18n:
    """Internationalization helper class"""

    def __init__(self, lang: str = LANG_ZH):
        """Initialize with language code"""
        self.lang = lang if lang in [LANG_EN, LANG_ZH] else LANG_ZH

    def get(self, key: str, **kwargs) -> str:
        """
        Get translated string by key.

        Args:
            key: String key
            **kwargs: Format arguments

        Returns:
            Translated and formatted string
        """
        if key not in STRINGS:
            return key

        text = STRINGS[key].get(self.lang, STRINGS[key].get(LANG_EN, key))

        if kwargs:
            try:
                text = text.format(**kwargs)
            except KeyError:
                pass

        return text

    def set_language(self, lang: str):
        """Set current language"""
        if lang in [LANG_EN, LANG_ZH]:
            self.lang = lang


# Global instance (default to Chinese)
i18n = I18n(LANG_ZH)


def t(key: str, **kwargs) -> str:
    """Shorthand for i18n.get()"""
    return i18n.get(key, **kwargs)


def set_language(lang: str):
    """Set global language"""
    i18n.set_language(lang)


def get_language() -> str:
    """Get current language"""
    return i18n.lang
