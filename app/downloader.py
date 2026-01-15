"""
Disney PhotoPass Photo Downloader
Refactored from fetch_photos_lite.py for GUI integration.
"""

import asyncio
from pathlib import Path
from typing import Callable, Optional, List
from dataclasses import dataclass

import httpx

from app.i18n import t


@dataclass
class DownloadProgress:
    """Progress information for downloads"""
    current: int
    total: int
    filename: str
    status: str  # 'downloading', 'completed', 'skipped', 'failed'


@dataclass
class PhotoPassCard:
    """Represents a PhotoPass card/code"""
    code: str
    date: str
    photo_count: int = 0


class DisneyPhotoDownloader:
    """Downloads photos from Shanghai Disney PhotoPass using API"""

    API_BASE = "https://shdrapi-pg.digiphotoglobal.cn/api/v1"

    def __init__(
        self,
        access_token: str,
        output_dir: str = "",
        on_progress: Optional[Callable[[DownloadProgress], None]] = None,
        on_status: Optional[Callable[[str], None]] = None,
    ):
        """
        Initialize downloader.

        Args:
            access_token: JWT access token from login
            output_dir: Directory to save downloaded photos
            on_progress: Callback for download progress updates
            on_status: Callback for status message updates
        """
        self.access_token = access_token
        self.output_dir = Path(output_dir) if output_dir else None
        if self.output_dir:
            self.output_dir.mkdir(exist_ok=True)
        self.on_progress = on_progress
        self.on_status = on_status

        self.headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Origin": "https://www.magicalphotos.cn",
            "Referer": "https://www.magicalphotos.cn/",
            "Authorization": f"Bearer {access_token}",
        }

    def _update_status(self, message: str):
        """Send status update"""
        if self.on_status:
            self.on_status(message)

    def _update_progress(self, current: int, total: int, filename: str, status: str):
        """Send progress update"""
        if self.on_progress:
            self.on_progress(DownloadProgress(current, total, filename, status))

    async def get_albums(self, client: httpx.AsyncClient) -> list:
        """Get list of available albums (dates with photos)"""
        self._update_status(t("fetching_album_list"))

        try:
            response = await client.post(
                f"{self.API_BASE}/Guest/Albums",
                json={},
                headers=self.headers,
            )
            data = response.json()
            albums = data.get("Dates", [])
            self._update_status(t("found_albums", count=len(albums)))
            return albums
        except Exception as e:
            self._update_status(t("error") + f": {e}")
            return []

    async def get_guest_codes(self, client: httpx.AsyncClient, date: str) -> list:
        """Get PhotoPass codes for a specific date"""
        try:
            response = await client.get(
                f"{self.API_BASE}/Guest/GuestCodes",
                params={"albumdate": date},
                headers=self.headers,
            )
            data = response.json()
            codes = data.get("GuestCodes", [])
            return codes
        except Exception as e:
            self._update_status(t("error") + f": {e}")
            return []

    async def get_photos(self, client: httpx.AsyncClient, code: str, date: str) -> list:
        """Get all photos for a specific code and date with pagination"""
        all_photos = []
        offset = 0
        limit = 20

        while True:
            try:
                response = await client.get(
                    f"{self.API_BASE}/Guest/Photos",
                    params={
                        "Code": code,
                        "Date": date,
                        "Limit": limit,
                        "Offset": offset,
                    },
                    headers=self.headers,
                )
                data = response.json()
                photos = data.get("Photos", [])

                if not photos:
                    break

                all_photos.extend(photos)
                offset += limit

                if len(photos) < limit:
                    break

            except Exception as e:
                self._update_status(t("error") + f": {e}")
                break

        return all_photos

    async def fetch_all_cards(
        self,
        on_card_progress: Optional[Callable[[int, int, str], None]] = None
    ) -> List[PhotoPassCard]:
        """
        Fetch all available PhotoPass cards/codes.

        Args:
            on_card_progress: Callback(current, total, message) for progress updates

        Returns:
            List of PhotoPassCard objects with code, date, and photo count (unique photos only)
        """
        cards = []
        # Track all unique photo IDs across all cards to avoid double-counting
        seen_photo_ids = set()

        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            albums = await self.get_albums(client)

            if not albums:
                return cards

            # Count total codes first
            total_codes = 0
            album_codes = []
            for i, album in enumerate(albums):
                date = album.get("Date", "")
                if on_card_progress:
                    on_card_progress(i, len(albums), f"Scanning album {date}...")
                guest_codes = await self.get_guest_codes(client, date)
                codes = [gc.get("Code", "") for gc in guest_codes if gc.get("Code")]
                album_codes.append((date, codes))
                total_codes += len(codes)

            # Now fetch photo counts for each code
            current = 0
            for date, codes in album_codes:
                for code in codes:
                    current += 1
                    if on_card_progress:
                        on_card_progress(current, total_codes, f"Fetching {code}...")

                    photos = await self.get_photos(client, code, date)

                    # Count only unique paid photos not seen before
                    unique_paid_count = 0
                    for p in photos:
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

    async def download_photo(
        self,
        client: httpx.AsyncClient,
        photo: dict,
        index: int,
        total: int,
    ) -> bool:
        """Download a single photo"""
        photo_id = photo.get("PhotoID", "unknown")
        original_url = photo.get("Original")
        location = photo.get("Location", "Unknown").replace("/", "-").replace(" ", "_")
        capture_date = photo.get("CaptureDate", "")[:10]
        is_paid = photo.get("IsPaid", False)

        # Create filename with location and date
        filename = f"{capture_date}_{location}_{photo_id}.jpg"
        filepath = self.output_dir / filename

        if not original_url:
            self._update_progress(index, total, filename, "skipped")
            return False

        if not is_paid:
            self._update_progress(index, total, filename, "skipped")
            return False

        if filepath.exists():
            self._update_progress(index, total, filename, "skipped")
            return True

        try:
            self._update_progress(index, total, filename, "downloading")
            response = await client.get(original_url, timeout=60.0)

            if response.status_code == 200:
                filepath.write_bytes(response.content)
                self._update_progress(index, total, filename, "completed")
                return True
            else:
                self._update_progress(index, total, filename, "failed")
                return False

        except Exception as e:
            self._update_progress(index, total, filename, "failed")
            return False

    async def run(self, selected_codes: Optional[List[str]] = None) -> dict:
        """
        Main execution flow.

        Args:
            selected_codes: Optional list of card codes to download. If None, downloads all.

        Returns:
            dict with 'total', 'downloaded', 'skipped', 'failed' counts
        """
        self._update_status(t("starting_download"))

        results = {
            "total": 0,
            "downloaded": 0,
            "skipped": 0,
            "failed": 0,
        }

        # Shared counter for real-time progress
        completed_count = 0

        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            # Test token validity
            self._update_status(t("validating_token"))

            # Get albums
            albums = await self.get_albums(client)

            if not albums:
                self._update_status(t("no_albums_found"))
                return results

            # Collect all photos from all albums
            all_photos = []
            for i, album in enumerate(albums):
                date = album.get("Date", "")
                self._update_status(t("scanning_album_progress", current=i+1, total=len(albums), date=date))
                guest_codes = await self.get_guest_codes(client, date)
                codes = [gc.get("Code") for gc in guest_codes if gc.get("Code")]

                # Filter by selected codes if specified
                if selected_codes:
                    codes = [c for c in codes if c in selected_codes]

                for code in codes:
                    photos = await self.get_photos(client, code, date)
                    for photo in photos:
                        photo["_date"] = date
                        photo["_code"] = code
                    all_photos.extend(photos)

            # Remove duplicates based on PhotoID
            unique_photos = {}
            for photo in all_photos:
                pid = photo.get("PhotoID")
                if pid and pid not in unique_photos:
                    unique_photos[pid] = photo

            photos_to_download = list(unique_photos.values())

            # Filter to only paid photos
            paid_photos = [p for p in photos_to_download if p.get("IsPaid")]

            results["total"] = len(paid_photos)
            self._update_status(t("found_photos_to_download", count=len(paid_photos)))

            if not paid_photos:
                self._update_status(t("no_purchased_photos"))
                return results

            # Download photos concurrently with real-time progress
            self._update_status(t("downloading_photos", count=len(paid_photos)))

            semaphore = asyncio.Semaphore(5)  # Limit concurrent downloads

            async def download_with_semaphore(photo, idx, total):
                nonlocal completed_count
                async with semaphore:
                    result = await self.download_photo(client, photo, idx, total)
                    completed_count += 1
                    # Update progress after each completion
                    self._update_progress(completed_count, total, "", "progress")
                    return result

            tasks = [
                download_with_semaphore(photo, i + 1, len(paid_photos))
                for i, photo in enumerate(paid_photos)
            ]

            download_results = await asyncio.gather(*tasks)

            # Count results
            for success in download_results:
                if success:
                    results["downloaded"] += 1
                else:
                    results["failed"] += 1

            self._update_status(
                t("download_complete", downloaded=results['downloaded'], total=results['total'])
            )

        return results


async def test_token(access_token: str) -> bool:
    """
    Test if an access token is valid by making a test API call.

    Args:
        access_token: JWT access token to test

    Returns:
        True if token is valid, False otherwise
    """
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"https://shdrapi-pg.digiphotoglobal.cn/api/v1/Guest/Albums",
                json={},
                headers=headers,
            )
            # A valid token returns 200, invalid returns 401
            return response.status_code == 200
    except Exception:
        return False


async def fetch_cards(
    access_token: str,
    on_progress: Optional[Callable[[int, int, str], None]] = None
) -> List[PhotoPassCard]:
    """
    Fetch all available PhotoPass cards for a token.

    Args:
        access_token: JWT access token
        on_progress: Callback(current, total, message) for progress updates

    Returns:
        List of PhotoPassCard objects
    """
    downloader = DisneyPhotoDownloader(access_token)
    return await downloader.fetch_all_cards(on_card_progress=on_progress)
