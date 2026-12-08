"""Serve the extracted presentation locally. No third-party packages are required."""
import argparse
import functools
import http.server
import threading
import webbrowser
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0, help="Choose a port or let your computer choose one.")
    parser.add_argument("--no-browser", action="store_true")
    options = parser.parse_args()
    site = Path(__file__).resolve().parent / "site"
    if not (site / "index.html").is_file():
        parser.exit(2, "Extract the full ZIP and keep present.py beside the site folder.\n")

    class PresenterHandler(http.server.SimpleHTTPRequestHandler):
        extensions_map = {
            **http.server.SimpleHTTPRequestHandler.extensions_map,
            ".mjs": "text/javascript",
            ".js": "text/javascript",
            ".webp": "image/webp",
            ".avif": "image/avif",
        }

    handler = functools.partial(PresenterHandler, directory=str(site))
    with http.server.ThreadingHTTPServer(("127.0.0.1", options.port), handler) as server:
        url = "http://127.0.0.1:{}/".format(server.server_port)
        print("Absolute Trust is available at " + url, flush=True)
        print("Leave this window open while presenting. Press Ctrl+C to finish.", flush=True)
        if not options.no_browser:
            threading.Timer(0.25, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
