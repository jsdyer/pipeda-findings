"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.wait_for_selector("#rows article")
                page.click('[data-trail="loyalty-cards"]')
                assert page.locator('#rows article').count() == 2
                page.reload()
                page.wait_for_selector('#rows article')
                assert page.locator('#rows article').count() == 2
                page.click('#add')
                assert page.locator('#pins article').count() == 2
                with page.expect_download() as download:
                    page.click('#export')
                assert download.value.suggested_filename.endswith('.txt')
                page.click('#guide a')
                assert page.locator('article').count() == 2
                page.locator('nav a').first.click()
                page.wait_for_selector('#rows article')
                page.fill("#query","2026-003")
                page.select_option("#outcome","Conditionally resolved")
                assert page.locator("#rows article").count() == 1
                page.locator("#rows button").first.click()
                assert page.locator("#compare").is_visible()
                assert "cellphone" in page.locator("#pins").inner_text()
                page.select_option("#outcome","")
                page.fill("#query","")
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                assert not errors, errors
                browser.close()
            print("Browser checks passed: published records, interactive filters and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
