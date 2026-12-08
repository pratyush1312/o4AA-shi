"""Exercise the extracted offline deliverable in Chromium while refusing off-device requests."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="absolute-trust-offline-test-") as tmp:
        root = Path(tmp)
        with ZipFile(options.bundle) as zip_file:
            zip_file.extractall(root)
        process = subprocess.Popen(
            [sys.executable, str(root / "present.py"), "--no-browser"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
        try:
            url = process.stdout.readline().strip().split()[-1]
            assert url.startswith("http://127.0.0.1:"), url
            errors, remote, failures = [], [], []
            with sync_playwright() as browser_api:
                browser = browser_api.chromium.launch(executable_path=options.chrome, args=["--no-sandbox", "--disable-dev-shm-usage"])
                context = browser.new_context(viewport={"width":1440, "height":900}, reduced_motion="reduce")
                page = context.new_page()
                def block_remote(route):
                    request_url = urlsplit(route.request.url)
                    if request_url.scheme in ("http", "https") and request_url.hostname != "127.0.0.1":
                        remote.append(route.request.url)
                        route.abort()
                    else:
                        route.continue_()
                context.route("**/*", block_remote)
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("response", lambda response: failures.append(response.url) if response.status >= 400 else None)
                page.goto(url)
                page.wait_for_selector(".loader.ready", state="attached")
                assert page.get_by_role("heading", level=1).is_visible()
                assert page.locator('[data-act="print"]').is_disabled()
                for route, count in [("browser",1),("endpoint",4),("managed",6),("import",7)]:
                    button = page.locator(f'button[data-route="{route}"]')
                    button.click()
                    assert page.locator(".di-total").inner_text() == str(count)
                    button.click()
                    assert page.locator(".di-total").inner_text() == str(count)
                page.locator('[data-act="print"]').click()
                page.wait_for_function("document.querySelector('.di-printer-canvas')?.dataset.frame === '240'")
                assert page.locator("[data-receipt-id]").count() == 7
                page.locator('[data-act="review"]').click()
                assert page.locator(".di-review").is_visible()
                page.locator('[data-act="reset"]').click()
                assert page.locator(".di-total").inner_text() == "0"
                assert not errors and not remote and not failures, (errors, remote, failures)
                report={"source":"extracted presenter ZIP", "browser":browser.version, "external_requests":remote,
                        "failed_responses":failures,"javascript_errors":errors,"completed_routes":["browser","endpoint","managed","import"],
                        "repeat_route_counts":[1,4,6,7],"receipt_records":7,"printer_final_frame":240,"reset_records":0}
                options.out.write_text(json.dumps(report, indent=2)+"\n")
                browser.close()
        finally:
            process.terminate()
            process.wait(timeout=10)


if __name__ == "__main__":
    main()
