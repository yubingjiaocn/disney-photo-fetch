#!/usr/bin/env python3
"""
Standalone login window script.
Run as a subprocess to avoid main thread conflicts with Flet.
Outputs the token to stdout on success.
"""

import sys
import time
import threading
import webview


class LoginCapture:
    """Captures login token from Disney PhotoPass website"""

    LOGIN_URL = "https://www.magicalphotos.cn/login"

    def __init__(self):
        self.token = None
        self.window = None
        self._monitoring = False
        self._closed = False

    def _on_loaded(self):
        """Called when page is loaded"""
        if not self._monitoring:
            self._monitoring = True
            threading.Thread(target=self._monitor_for_token, daemon=True).start()

    def _on_closing(self):
        """Called when window is about to close"""
        self._closed = True
        self._monitoring = False
        return True

    def _try_extract_token(self):
        """Try to extract token from storage"""
        if not self.window:
            return None

        js_code = '''
        (function() {
            var keys = ['accessToken', 'token', 'access_token', 'AccessCode',
                        'auth_token', 'jwt', 'bearer'];
            for (var i = 0; i < keys.length; i++) {
                var val = localStorage.getItem(keys[i]);
                if (val && val.length > 20) return val;
            }
            for (var i = 0; i < keys.length; i++) {
                var val = sessionStorage.getItem(keys[i]);
                if (val && val.length > 20) return val;
            }
            for (var j = 0; j < localStorage.length; j++) {
                var key = localStorage.key(j);
                if (key && (key.toLowerCase().includes('token') ||
                           key.toLowerCase().includes('auth') ||
                           key.toLowerCase().includes('access'))) {
                    var val = localStorage.getItem(key);
                    if (val && val.length > 20) return val;
                }
            }
            return null;
        })()
        '''
        try:
            result = self.window.evaluate_js(js_code)
            if result and isinstance(result, str) and len(result) > 20:
                return result
        except Exception:
            pass
        return None

    def _monitor_for_token(self):
        """Background thread to monitor for token"""
        check_count = 0
        max_checks = 600  # 5 minutes max

        while self._monitoring and check_count < max_checks:
            if self._closed:
                break

            time.sleep(0.5)
            check_count += 1

            token = self._try_extract_token()
            if token:
                self.token = token
                self._monitoring = False
                # Print token to stdout for parent process
                print(f"TOKEN:{token}", flush=True)
                if self.window:
                    try:
                        self.window.destroy()
                    except Exception:
                        pass
                break

    def run(self):
        """Show login window"""
        self.window = webview.create_window(
            title="Login to Disney PhotoPass",
            url=self.LOGIN_URL,
            width=1024,
            height=768,
            resizable=True,
        )
        self.window.events.loaded += self._on_loaded
        self.window.events.closing += self._on_closing
        webview.start(debug=False)

        # If window closed without token, print empty
        if not self.token:
            print("TOKEN:", flush=True)


if __name__ == "__main__":
    login = LoginCapture()
    login.run()
