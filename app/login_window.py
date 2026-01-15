"""
Disney PhotoPass Login Window
Launches login in a subprocess to avoid main thread conflicts.
"""

import subprocess
import sys
import threading
from pathlib import Path
from typing import Callable, Optional


def show_login_window(
    on_token_received: Callable[[str], None],
    on_error: Optional[Callable[[str], None]] = None,
    on_closed: Optional[Callable[[], None]] = None,
):
    """
    Show login window in a subprocess.

    Args:
        on_token_received: Callback when token is captured
        on_error: Callback on error
        on_closed: Callback when window closed without token
    """
    def run():
        try:
            # Determine how to run the login subprocess
            if getattr(sys, 'frozen', False):
                # Running as PyInstaller bundle - call self with --login flag
                cmd = [sys.executable, "--login"]
            else:
                # Running as script - run login_subprocess.py directly
                script_path = Path(__file__).parent / "login_subprocess.py"
                cmd = [sys.executable, str(script_path)]

            # Run as subprocess
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600,  # 10 minute timeout
            )

            # Parse output for token
            for line in result.stdout.split('\n'):
                if line.startswith("TOKEN:"):
                    token = line[6:].strip()
                    if token:
                        on_token_received(token)
                        return

            # No token found
            if on_closed:
                on_closed()

        except subprocess.TimeoutExpired:
            if on_error:
                on_error("Login timed out")
            elif on_closed:
                on_closed()
        except Exception as e:
            if on_error:
                on_error(str(e))
            elif on_closed:
                on_closed()

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread
