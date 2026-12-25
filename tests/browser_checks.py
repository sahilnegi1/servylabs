"""Run exactly the same in-browser checks as the manual QA preview."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from stage_checks import stage


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    with tempfile.TemporaryDirectory() as td, sync_playwright() as api:
        root = Path(td) / "preview"
        stage(root)
        handler = partial(QuietHandler, directory=str(root))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as site:
            threading.Thread(target=site.serve_forever,daemon=True).start()
            try:
                browser = api.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
                page = browser.new_page(reduced_motion="reduce")
                page.goto(f"http://127.0.0.1:{site.server_port}/_qa/browser.html")
                status = page.locator("#result[data-result]")
                status.wait_for(timeout=120000)
                print(page.locator("body").inner_text())
                if status.get_attribute("data-result") != "pass":
                    raise SystemExit(1)
                browser.close()
            finally:
                site.shutdown()


if __name__ == "__main__":
    main()
