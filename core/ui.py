import time

import webview


class UI:
    def __init__(self, api, html_path):
        self._allow_close = False
        self.window = webview.create_window(
            "Sumas",
            html_path,
            js_api=api,
            fullscreen=True,
            on_top=True,
            frameless=True,
            hidden=True,
        )
        self.window.events.closing += self._on_closing

    def _on_closing(self):
        return self._allow_close  # False cancela el cierre (Alt+F4)

    def wait_ready(self):
        self.window.events.loaded.wait()
        time.sleep(1)

    def show_block(self):
        self.window.show()
        self.window.evaluate_js("startBlock()")

    def hide(self):
        self.window.hide()

    def quit(self):
        self._allow_close = True
        self.window.destroy()
