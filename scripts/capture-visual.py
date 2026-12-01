"""Photograph public static HTML and bind the images to this workflow run."""

import functools
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class StaticPage(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
        super().end_headers()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(page, image):
    handler = functools.partial(StaticPage, directory=str(page.parent))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, tempfile.TemporaryDirectory() as profile:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            subprocess.run(
                [
                    os.environ.get("CHROME", "google-chrome"),
                    "--headless",
                    "--disable-gpu",
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--no-proxy-server",
                    "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                    f"--user-data-dir={profile}",
                    "--window-size=800,600",
                    f"--screenshot={image.resolve()}",
                    f"http://127.0.0.1:{server.server_port}/index.html",
                ],
                check=True,
                timeout=60,
            )
        finally:
            server.shutdown()
            thread.join()
    if image.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Capture did not produce a PNG screenshot.")


def main(pages, output):
    output.mkdir(exist_ok=False)
    images = {}
    builds = {}
    for side in ("base", "head"):
        page = pages / side / "index.html"
        image = output / f"{side}-home.png"
        capture(page, image)
        images[image.name] = sha(image)
        builds[side] = {"index.html": sha(page)}
    manifest = {
        "repo": os.environ["GITHUB_REPOSITORY"],
        "pr": int(os.environ["PR_NUMBER"]),
        "request": os.environ["REQUEST"],
        "base": os.environ["BASE"],
        "head": os.environ["CANDIDATE"],
        "run": int(os.environ["GITHUB_RUN_ID"]),
        "attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]),
        "images": images,
        "builds": builds,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, sort_keys=True), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
