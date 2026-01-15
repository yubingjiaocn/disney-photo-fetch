#!/usr/bin/env python3
"""
Disney PhotoPass Downloader - GUI Application
A desktop application to download purchased photos from Shanghai Disney PhotoPass.
Compatible with Flet 0.70+
"""

import asyncio
import sys
from pathlib import Path
from typing import List

import flet as ft

# Add parent directory to path for imports when running as script
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent.parent))

from app.downloader import DisneyPhotoDownloader, DownloadProgress, PhotoPassCard, fetch_cards
from app.login_window import show_login_window
from app.i18n import t, set_language, get_language, LANG_EN, LANG_ZH


class DisneyPhotoPassApp:
    """Main application class"""

    def __init__(self, page: ft.Page):
        self.page = page
        self.token = None
        self.is_downloading = False
        self.cards: List[PhotoPassCard] = []
        self.selected_codes: List[str] = []

        # Set default download path to "downloads" subfolder
        self.download_path = self._get_default_download_path()

        self._setup_page()
        self._create_ui()

    def _get_default_download_path(self) -> str:
        """Get default download path (downloads subfolder next to the app)"""
        # Try to get the directory where the script is located
        if getattr(sys, 'frozen', False):
            # Running as compiled exe
            app_dir = Path(sys.executable).parent
        else:
            # Running as script
            app_dir = Path(__file__).parent.parent

        download_dir = app_dir / "downloads"
        download_dir.mkdir(exist_ok=True)
        return str(download_dir)

    def _update_ui(
        self,
        progress_value: float = None,
        progress_text: str = None,
        status_text: str = None,
        current_file: str = None,
        is_working: bool = None,
    ):
        """Update UI elements and call page.update()"""
        if is_working is not None:
            self.spinner.visible = is_working
        if status_text is not None:
            self.status_text.value = status_text
        if progress_value is not None:
            self.progress_bar.value = progress_value
        if progress_text is not None:
            self.progress_text.value = progress_text
        if current_file is not None:
            self.current_file_text.value = current_file
        self.page.update()

    def _setup_page(self):
        """Configure page settings"""
        self.page.title = t("app_title")
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.window.width = 600
        self.page.window.height = 650
        self.page.window.resizable = True
        self.page.padding = 20

        # Set app icon (handle PyInstaller bundle)
        if getattr(sys, 'frozen', False):
            # Running as PyInstaller bundle
            base_path = Path(sys._MEIPASS)
        else:
            # Running as script
            base_path = Path(__file__).parent.parent

        icon_path = base_path / "assets" / "icon.png"
        if icon_path.exists():
            self.page.window.icon = str(icon_path)

        # Custom theme with Chinese font support (Windows 11)
        self.page.theme = ft.Theme(
            color_scheme_seed=ft.Colors.BLUE,
            font_family="Microsoft YaHei UI",
        )
        self.page.dark_theme = ft.Theme(
            color_scheme_seed=ft.Colors.BLUE,
            font_family="Microsoft YaHei UI",
        )

    def _create_ui(self):
        """Create all UI components"""
        # Language selector using PopupMenuButton
        self.language_button = ft.PopupMenuButton(
            icon=ft.Icons.LANGUAGE,
            tooltip=t("language"),
            items=[
                ft.PopupMenuItem(content=ft.Text("简体中文"), data=LANG_ZH, on_click=self._on_language_change),
                ft.PopupMenuItem(content=ft.Text("English"), data=LANG_EN, on_click=self._on_language_change),
            ],
        )

        # Title
        self.title = ft.Text(
            t("app_title"),
            size=28,
            weight=ft.FontWeight.BOLD,
            color=ft.Colors.BLUE_200,
        )

        self.subtitle = ft.Text(
            t("app_subtitle"),
            size=14,
            color=ft.Colors.GREY_400,
        )

        # Section labels (stored for language switching)
        self.download_location_label = ft.Text(t("download_location"), weight=ft.FontWeight.BOLD, size=14)
        self.authentication_label = ft.Text(t("authentication"), weight=ft.FontWeight.BOLD, size=14)
        self.download_label = ft.Text(t("download"), weight=ft.FontWeight.BOLD, size=14)

        # Folder selection (show default path)
        self.path_text = ft.Text(
            self.download_path,
            size=13,
            color=ft.Colors.GREEN_300,
            overflow=ft.TextOverflow.ELLIPSIS,
            max_lines=1,
            expand=True,
        )

        self.folder_button = ft.Button(
            content=t("select_folder"),
            icon=ft.Icons.FOLDER_OPEN,
            on_click=self._on_folder_click,
        )

        # Login section
        self.login_status = ft.Text(
            t("not_logged_in"),
            size=13,
            color=ft.Colors.ORANGE_300,
        )

        self.login_button = ft.Button(
            content=t("login_button"),
            icon=ft.Icons.LOGIN,
            on_click=self._on_login_click,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE_700,
                color=ft.Colors.WHITE,
            ),
        )

        self.manual_token_button = ft.TextButton(
            content=t("enter_token_manually"),
            on_click=self._on_manual_token_click,
            style=ft.ButtonStyle(color=ft.Colors.GREY_500),
        )

        # Card selection section (initially hidden)
        self.card_list = ft.Column(spacing=5)
        self.card_section_title = ft.Text(t("photopass_cards"), weight=ft.FontWeight.BOLD, size=14)
        self.select_all_button = ft.TextButton(
            content=t("select_all"),
            on_click=self._on_select_all,
            style=ft.ButtonStyle(color=ft.Colors.BLUE_300),
        )
        self.deselect_all_button = ft.TextButton(
            content=t("deselect_all"),
            on_click=self._on_deselect_all,
            style=ft.ButtonStyle(color=ft.Colors.GREY_500),
        )
        self.card_section = ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        self.card_section_title,
                        self.select_all_button,
                        self.deselect_all_button,
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    self.card_list,
                ], spacing=10),
                padding=15,
            ),
            visible=False,
        )

        # Download section
        self.download_button = ft.Button(
            content=t("download_photos"),
            icon=ft.Icons.DOWNLOAD,
            on_click=self._on_download_click,
            disabled=True,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.GREEN_700,
                color=ft.Colors.WHITE,
            ),
        )

        # Progress section
        self.spinner = ft.ProgressRing(
            width=16,
            height=16,
            stroke_width=2,
            color=ft.Colors.BLUE_400,
            visible=False,
        )

        self.status_text = ft.Text(
            t("ready"),
            size=14,
            color=ft.Colors.GREY_300,
        )

        self.progress_bar = ft.ProgressBar(
            width=530,
            value=0,
            color=ft.Colors.BLUE_400,
            bgcolor=ft.Colors.GREY_800,
        )

        self.progress_text = ft.Text(
            "",
            size=12,
            color=ft.Colors.GREY_500,
        )

        self.current_file_text = ft.Text(
            "",
            size=11,
            color=ft.Colors.GREY_600,
            overflow=ft.TextOverflow.ELLIPSIS,
            max_lines=1,
        )

        # Layout
        self.page.add(
            ft.Column(
                [
                    # Header with language selector
                    ft.Container(
                        content=ft.Row([
                            ft.Column([self.title, self.subtitle], spacing=5, expand=True),
                            self.language_button,
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        margin=ft.Margin.only(bottom=20),
                    ),

                    # Folder selection card
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                self.download_location_label,
                                ft.Row([
                                    self.folder_button,
                                    self.path_text,
                                ], spacing=10),
                            ], spacing=10),
                            padding=15,
                        ),
                    ),

                    ft.Container(height=10),

                    # Login card
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                self.authentication_label,
                                ft.Row([
                                    self.login_button,
                                    self.login_status,
                                ], spacing=10, alignment=ft.MainAxisAlignment.START),
                                self.manual_token_button,
                            ], spacing=10),
                            padding=15,
                        ),
                    ),

                    ft.Container(height=10),

                    # Card selection section
                    self.card_section,

                    ft.Container(height=10),

                    # Download card
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                self.download_label,
                                self.download_button,
                                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                                ft.Row([
                                    self.spinner,
                                    self.status_text,
                                ], spacing=8),
                                self.progress_bar,
                                self.progress_text,
                                self.current_file_text,
                            ], spacing=8),
                            padding=15,
                        ),
                    ),
                ],
                spacing=0,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            )
        )

    async def _on_folder_click(self, e):
        """Handle folder selection button click"""
        result = await ft.FilePicker().get_directory_path(
            dialog_title="Select Download Folder"
        )
        if result:
            self.download_path = result
            self.path_text.value = result
            self.path_text.color = ft.Colors.GREEN_300
            self._update_download_button()
            self.page.update()

    def _on_login_click(self, e):
        """Handle login button click"""
        self.login_button.disabled = True
        self.login_status.value = t("opening_login")
        self.login_status.color = ft.Colors.BLUE_300
        self.page.update()

        # Show login window in separate thread
        show_login_window(
            on_token_received=self._on_token_received,
            on_error=self._on_login_error,
            on_closed=self._on_login_closed,
        )

    def _on_token_received(self, token: str):
        """Handle successful token capture"""
        self.token = token
        self.login_status.value = t("logged_in_fetching")
        self.login_status.color = ft.Colors.BLUE_300
        self.login_button.disabled = False
        self.login_button.content = t("relogin_button")
        self.page.update()

        # Fetch available cards using page.run_task for proper async handling
        self.page.run_task(self._fetch_cards_async)

    async def _fetch_cards_async(self):
        """Fetch available PhotoPass cards asynchronously"""
        # Show spinner and progress bar during fetch
        self._update_ui(
            progress_value=0,
            status_text=t("fetching_cards"),
            is_working=True,
        )

        try:
            # Create progress callback that updates UI
            async def on_card_progress(current: int, total: int, message: str):
                """Update progress during card fetching"""
                progress_value = current / total if total > 0 else 0
                self._update_ui(
                    progress_value=progress_value,
                    status_text=message,
                )
                # Small delay to allow UI to update
                await asyncio.sleep(0.01)

            # Fetch cards
            self.cards = await self._fetch_cards_with_progress(on_card_progress)

            # Update UI with cards
            self.card_list.controls.clear()

            if self.cards:
                # Select all by default
                self.selected_codes = [card.code for card in self.cards]

                for card in self.cards:
                    checkbox = ft.Checkbox(
                        label=t("card_info", code=card.code, date=card.date, count=card.photo_count),
                        value=True,
                        data=card.code,
                        on_change=self._on_card_checkbox_change,
                    )
                    self.card_list.controls.append(checkbox)

                self.card_section.visible = True
                self.login_status.value = t("logged_in_found_cards", count=len(self.cards))
                self.login_status.color = ft.Colors.GREEN_300
            else:
                self.login_status.value = t("logged_in_no_cards")
                self.login_status.color = ft.Colors.ORANGE_300

            # Reset progress bar and hide spinner
            self._update_ui(
                progress_value=0,
                status_text=t("ready_to_download"),
                is_working=False,
            )
            self._update_download_button()
            self.page.update()

        except Exception as e:
            self.login_status.value = t("error_fetching_cards", error=str(e))
            self.login_status.color = ft.Colors.RED_300
            self._update_ui(
                progress_value=0,
                status_text=t("error"),
                is_working=False,
            )
            self.page.update()

    async def _fetch_cards_with_progress(self, on_progress):
        """Fetch cards with async progress callback"""
        import httpx

        cards = []
        seen_photo_ids = set()

        headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Origin": "https://www.magicalphotos.cn",
            "Referer": "https://www.magicalphotos.cn/",
            "Authorization": f"Bearer {self.token}",
        }

        API_BASE = "https://shdrapi-pg.digiphotoglobal.cn/api/v1"

        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            # Get albums
            await on_progress(0, 1, t("fetching_album_list"))
            response = await client.post(f"{API_BASE}/Guest/Albums", json={}, headers=headers)
            data = response.json()
            albums = data.get("Dates", [])

            if not albums:
                return cards

            # Get codes for each album
            total_codes = 0
            album_codes = []
            for i, album in enumerate(albums):
                date = album.get("Date", "")
                await on_progress(i, len(albums), t("scanning_album", date=date))

                response = await client.get(
                    f"{API_BASE}/Guest/GuestCodes",
                    params={"albumdate": date},
                    headers=headers,
                )
                guest_codes = response.json().get("GuestCodes", [])
                codes = [gc.get("Code", "") for gc in guest_codes if gc.get("Code")]
                album_codes.append((date, codes))
                total_codes += len(codes)

            # Fetch photo counts for each code
            current = 0
            for date, codes in album_codes:
                for code in codes:
                    current += 1
                    await on_progress(current, total_codes, t("fetching_code", code=code))

                    # Get photos for this code
                    all_photos = []
                    offset = 0
                    limit = 20

                    while True:
                        response = await client.get(
                            f"{API_BASE}/Guest/Photos",
                            params={"Code": code, "Date": date, "Limit": limit, "Offset": offset},
                            headers=headers,
                        )
                        photos = response.json().get("Photos", [])
                        if not photos:
                            break
                        all_photos.extend(photos)
                        offset += limit
                        if len(photos) < limit:
                            break

                    # Count unique paid photos
                    unique_paid_count = 0
                    for p in all_photos:
                        if p.get("IsPaid"):
                            pid = p.get("PhotoID")
                            if pid and pid not in seen_photo_ids:
                                seen_photo_ids.add(pid)
                                unique_paid_count += 1

                    cards.append(PhotoPassCard(
                        code=code,
                        date=date,
                        photo_count=unique_paid_count,
                    ))

        return cards

    def _on_card_checkbox_change(self, e):
        """Handle card checkbox change"""
        code = e.control.data
        if e.control.value:
            if code not in self.selected_codes:
                self.selected_codes.append(code)
        else:
            if code in self.selected_codes:
                self.selected_codes.remove(code)

        self._update_download_button()
        self.page.update()

    def _on_select_all(self, e):
        """Select all cards"""
        self.selected_codes = [card.code for card in self.cards]
        for control in self.card_list.controls:
            if isinstance(control, ft.Checkbox):
                control.value = True
        self._update_download_button()
        self.page.update()

    def _on_deselect_all(self, e):
        """Deselect all cards"""
        self.selected_codes = []
        for control in self.card_list.controls:
            if isinstance(control, ft.Checkbox):
                control.value = False
        self._update_download_button()
        self.page.update()

    def _on_login_error(self, error: str):
        """Handle login error"""
        self.login_status.value = t("login_error", error=error)
        self.login_status.color = ft.Colors.RED_300
        self.login_button.disabled = False
        self.page.update()

    def _on_login_closed(self):
        """Handle login window closed without token"""
        if not self.token:
            self.login_status.value = t("login_cancelled")
            self.login_status.color = ft.Colors.ORANGE_300
        self.login_button.disabled = False
        self.page.update()

    def _on_manual_token_click(self, e):
        """Handle manual token entry click"""
        # Show dialog for manual token entry
        def on_submit(e):
            token = self.token_field.value.strip()
            if token:
                # Remove "Bearer " prefix if included
                if token.lower().startswith("bearer "):
                    token = token[7:]
                self.page.close(self.dialog)
                self._on_token_received(token)

        self.token_field = ft.TextField(
            label=t("access_token"),
            hint_text=t("paste_token_hint"),
            multiline=True,
            min_lines=3,
            max_lines=5,
        )

        self.dialog = ft.AlertDialog(
            title=ft.Text(t("enter_token_title")),
            content=ft.Column([
                ft.Text(
                    t("token_instructions"),
                    size=12,
                ),
                self.token_field,
            ], tight=True, spacing=10),
            actions=[
                ft.TextButton(t("cancel"), on_click=lambda e: self.page.close(self.dialog)),
                ft.Button(content=t("submit"), on_click=on_submit),
            ],
        )

        self.page.open(self.dialog)

    def _update_download_button(self):
        """Update download button state based on token, path, and selected cards"""
        can_download = (
            self.token and
            self.download_path and
            len(self.selected_codes) > 0 and
            not self.is_downloading
        )
        self.download_button.disabled = not can_download

        # Update button text to show selected count
        if self.cards:
            total_photos = sum(c.photo_count for c in self.cards if c.code in self.selected_codes)
            self.download_button.content = t("download_n_photos", count=total_photos)

    def _on_download_click(self, e):
        """Handle download button click"""
        if not self.token or not self.download_path or not self.selected_codes:
            return

        self.is_downloading = True
        self.download_button.disabled = True
        self.login_button.disabled = True
        self.folder_button.disabled = True

        self._update_ui(
            progress_value=0,
            progress_text="",
            status_text=t("starting_download"),
            current_file="",
            is_working=True,
        )

        # Run download using page.run_task for proper async handling
        self.page.run_task(self._run_download_async)

    async def _run_download_async(self):
        """Run download asynchronously with proper UI updates"""
        try:
            downloader = DisneyPhotoDownloader(
                access_token=self.token,
                output_dir=self.download_path,
                on_progress=self._on_progress_sync,
                on_status=self._on_status_sync,
            )

            # Store reference to update UI from callbacks
            self._pending_updates = []

            results = await downloader.run(selected_codes=self.selected_codes)

            # Show completion message
            self._update_ui(
                progress_value=1.0,
                status_text=t("download_complete", downloaded=results['downloaded'], total=results['total']),
                is_working=False,
            )

        except Exception as e:
            self._update_ui(
                status_text=t("login_error", error=str(e)),
                is_working=False,
            )

        finally:
            self.is_downloading = False
            self.download_button.disabled = False
            self.login_button.disabled = False
            self.folder_button.disabled = False
            self._update_download_button()
            self.page.update()

    def _on_progress_sync(self, progress: DownloadProgress):
        """Handle progress update from downloader (called from async context)"""
        progress_value = progress.current / progress.total if progress.total > 0 else 0
        self.spinner.visible = True
        self.progress_bar.value = progress_value
        self.progress_text.value = t("photos_progress", current=progress.current, total=progress.total)
        self.current_file_text.value = t("current_file", filename=progress.filename) if progress.filename else ""
        self.page.update()

    def _on_status_sync(self, message: str):
        """Handle status update from downloader (called from async context)"""
        self.status_text.value = message
        self.page.update()

    def _on_language_change(self, e):
        """Handle language change"""
        new_lang = e.control.data  # Get language code from PopupMenuItem data
        set_language(new_lang)
        self._refresh_all_text()
        self.page.update()

    def _refresh_all_text(self):
        """Refresh all UI text with current language"""
        # Update page title
        self.page.title = t("app_title")

        # Update header
        self.title.value = t("app_title")
        self.subtitle.value = t("app_subtitle")

        # Update section labels
        self.download_location_label.value = t("download_location")
        self.authentication_label.value = t("authentication")
        self.download_label.value = t("download")

        # Update buttons and labels
        self.folder_button.content = t("select_folder")

        # Update login status based on current state
        if self.token:
            if self.cards:
                self.login_status.value = t("logged_in_found_cards", count=len(self.cards))
            else:
                self.login_status.value = t("logged_in_no_cards")
            self.login_button.content = t("relogin_button")
        else:
            self.login_status.value = t("not_logged_in")
            self.login_button.content = t("login_button")

        self.manual_token_button.content = t("enter_token_manually")

        # Update card section
        self.card_section_title.value = t("photopass_cards")
        self.select_all_button.content = t("select_all")
        self.deselect_all_button.content = t("deselect_all")

        # Update card checkboxes
        for i, control in enumerate(self.card_list.controls):
            if isinstance(control, ft.Checkbox) and i < len(self.cards):
                card = self.cards[i]
                control.label = t("card_info", code=card.code, date=card.date, count=card.photo_count)

        # Update download button
        if self.cards:
            total_photos = sum(c.photo_count for c in self.cards if c.code in self.selected_codes)
            self.download_button.content = t("download_n_photos", count=total_photos)
        else:
            self.download_button.content = t("download_photos")

        # Update status text if idle
        if not self.is_downloading:
            self.status_text.value = t("ready_to_download") if self.token else t("ready")


def main(page: ft.Page):
    """Main entry point"""
    DisneyPhotoPassApp(page)


def run_login_mode():
    """Run in login mode (for subprocess when packaged)"""
    from app.login_subprocess import LoginCapture
    login = LoginCapture()
    login.run()


if __name__ == "__main__":
    # Check if running in login mode (for packaged exe subprocess)
    if len(sys.argv) > 1 and sys.argv[1] == "--login":
        run_login_mode()
    else:
        # Normal Flet app mode
        # Get assets directory path
        if getattr(sys, 'frozen', False):
            # Running as PyInstaller bundle
            assets_path = Path(sys._MEIPASS) / "assets"
        else:
            # Running as script
            assets_path = Path(__file__).parent.parent / "assets"

        ft.run(main, assets_dir=str(assets_path))
