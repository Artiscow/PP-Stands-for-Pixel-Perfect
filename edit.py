#!/usr/bin/env python3
"""Open the doc with its editor able to save into the real file.

    python3 edit.py              serve this folder and open the doc in the browser
    python3 edit.py --no-open    only serve
    python3 edit.py --port 9000  use another port (unsaved drafts belong to one port)
    python3 edit.py --pack       only refresh the copies inside the page, then stop

A web page cannot write to the disk by itself, so the editor sends its result here.
Only this computer can connect. Saving touches one file, the document, and puts the
version it replaces in .backups/ first. Images added in the editor land in assets/.

The doc also opens by itself, with a double click and without this script. For that, the
end of the file holds copies of support.js and of every picture it uses. They are
refreshed at each start and each save; the real files stay in assets/.
Needs Python 3.8 or newer. With Pillow installed the copies of new pictures are smaller.
Stop it with Ctrl+C.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import re
import shutil
import tempfile
import threading
import time
import urllib.request
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

ROOT = Path(__file__).resolve().parent
DOC = ROOT / "PP Stands for Pixel Perfect.html"
BACKUPS = ROOT / ".backups"
KEEP = 50  # newest backups kept
MAX_BYTES = 64 * 1024 * 1024
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
TYPES = {".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
         ".gif": "image/gif", ".webp": "image/webp"}
OPEN, CLOSE = b'<script type="text/plain" id="px-files">\n', b"</script>\n"
LOCK = threading.Lock()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_whole(path: Path, data: bytes) -> None:
    """Write next to the target, then swap it in, so a crash never leaves half a file."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".saving-")
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        if path.exists():
            shutil.copymode(path, tmp)
        else:
            os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def split(data: bytes):
    """The page without the copies at its end, and those copies, one per line."""
    a = data.rfind(OPEN)
    b = data.find(CLOSE, a) if a >= 0 else -1
    if b < 0:
        return data, []
    return data[:a] + data[b + len(CLOSE):], data[a + len(OPEN):b].splitlines()


def shrink(path: Path, data: bytes):
    """The same pixels in fewer bytes where possible, else the file as it is."""
    kind = TYPES[path.suffix.lower()]
    if kind == "image/png":
        try:
            from PIL import Image
            im, out = Image.open(io.BytesIO(data)), io.BytesIO()
            if not getattr(im, "is_animated", False) and im.mode in {"RGB", "RGBA"} and "icc_profile" not in im.info:
                im.save(out, "WEBP", lossless=True, exact=True, quality=80, method=5)
                if len(out.getvalue()) < len(data):
                    return "image/webp", out.getvalue()
        except (ImportError, OSError, ValueError):
            pass
    return kind, data


def pack(data: bytes, known=()) -> bytes:
    """Refresh the copies of support.js and the pictures at the end of the page."""
    page, lines = split(data)
    lines = [*known, *lines]  # copies made earlier, reused when the file is still the same
    end = page.rfind(b"</body>")
    if end < 0:
        return data
    had = {}
    for line in lines:
        try:
            entry = json.loads(line)
            had[entry["path"], entry["sha"]] = line
        except (ValueError, KeyError, TypeError):
            pass
    used = set(re.findall(r"assets/[\w./-]+\.(?:png|jpe?g|gif|webp)", page.decode("utf-8"), re.I))
    out = []
    for name in ["support.js"] + sorted(used):
        path = (ROOT / name).resolve()
        if ROOT not in path.parents or not path.is_file():
            print("not found, so not copied into the page:", name, flush=True)
            continue
        raw = path.read_bytes()
        line = had.get((name, sha(raw)))  # an unchanged file keeps its line as it is
        if line is None:
            kind, small = shrink(path, raw)
            entry = {"path": name, "sha": sha(raw), "type": kind, "data": base64.b64encode(small).decode()}
            line = json.dumps(entry).encode()
        out.append(line + b"\n")
    return page[:end] + OPEN + b"".join(out) + CLOSE + page[end:]


def back_up(data: bytes) -> str:
    BACKUPS.mkdir(exist_ok=True)
    ignore = BACKUPS / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n")  # keeps the backups out of git
    stamp = time.strftime("%Y-%m-%d %H-%M-%S")
    path, n = BACKUPS / f"{stamp}.html", 1
    while path.exists():
        n += 1
        path = BACKUPS / f"{stamp} ({n}).html"
    path.write_bytes(data)
    old = sorted(BACKUPS.glob("*.html"), key=lambda p: p.stat().st_mtime_ns)
    for extra in old[:-KEEP]:
        extra.unlink()
    return path.name


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        # file times count whole seconds, so a cached page could miss a quick second save
        page = ".html" in getattr(self, "path", "")
        self.send_header("Cache-Control", "no-store" if page else "no-cache")
        super().end_headers()

    def log_message(self, *args):
        pass  # saves print their own line

    def reply(self, status: int, **body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def is_local(self) -> bool:
        """Turn away other websites that point their own name at this computer."""
        port = self.server.server_address[1]
        return self.headers.get("Host") in {f"127.0.0.1:{port}", f"localhost:{port}"}

    def do_HEAD(self):
        if not self.is_local():
            return self.reply(403, error="local use only")
        super().do_HEAD()

    def do_GET(self):
        if not self.is_local():
            return self.reply(403, error="local use only")
        if urlsplit(self.path).path == "/__edit":
            return self.reply(200, editor=True, file=DOC.name)
        super().do_GET()

    def do_POST(self):
        # The custom header makes a browser ask permission before another site may post here,
        # and that permission is never given.
        origin = self.headers.get("Origin")
        same = origin is None or origin == "http://" + self.headers.get("Host", "")
        if not (self.is_local() and same and self.headers.get("X-PPDoc-Edit") == "1"):
            self.close_connection = True
            return self.reply(403, error="local use only")
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            size = -1
        if not 0 < size <= MAX_BYTES:
            self.close_connection = True
            return self.reply(413, error="empty or too large")
        data = self.rfile.read(size)
        if len(data) != size:
            return self.reply(400, error="the upload was cut short")
        url = urlsplit(self.path)
        try:
            if url.path == "/__save":
                return self.save(data)
            if url.path == "/__asset":
                return self.asset(data, parse_qs(url.query).get("name", [""])[0])
        except OSError as err:
            return self.reply(500, error=f"could not write the file: {err}")
        self.reply(404, error="unknown address")

    def save(self, data: bytes):
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return self.reply(400, error="not a text file")
        parts = ("<x-dc>", 'id="page-wrap"', "</x-dc>", "data-dc-script", "</html>")
        if not all(part in text for part in parts):
            return self.reply(400, error="this does not look like the whole document")
        with LOCK:
            current = DOC.read_bytes()
            if self.headers.get("X-Base") != sha(current):
                return self.reply(409, error="the file changed on disk", hash=sha(current))
            backup = None
            data = pack(data, split(current)[1])
            if data != current:
                backup = back_up(split(current)[0])
                write_whole(DOC, data)
        print(time.strftime("%H:%M:%S"), "saved" if backup else "saved (no changes)", flush=True)
        self.reply(200, hash=sha(data), backup=backup)

    def asset(self, data: bytes, name: str):
        stem, ext = os.path.splitext(os.path.basename(name).lower())
        if ext not in IMAGE_TYPES:
            return self.reply(400, error="only png, jpg, gif and webp images")
        stem = re.sub(r"[^a-z0-9]+", "-", stem).strip("-")[:60] or "image"
        with LOCK:
            (ROOT / "assets").mkdir(exist_ok=True)
            path, n = ROOT / "assets" / (stem + ext), 1
            while path.exists() and path.read_bytes() != data:
                n += 1
                path = ROOT / "assets" / f"{stem}-{n}{ext}"
            if not path.exists():
                write_whole(path, data)
        print(time.strftime("%H:%M:%S"), "image", path.name, flush=True)
        self.reply(200, src=f"assets/{path.name}")


def refresh() -> None:
    with LOCK:
        current = DOC.read_bytes()
        data = pack(current)
        if data != current:
            write_whole(DOC, data)
            print("Refreshed the copies of support.js and the pictures inside the page", flush=True)


def already_running(url: str) -> bool:
    try:
        with urllib.request.urlopen(url + "__edit", timeout=2) as res:
            return json.load(res).get("editor") is True
    except (OSError, ValueError, AttributeError):
        return False


def main():
    ap = argparse.ArgumentParser(description="Open the doc with saving switched on.")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true", help="do not open a browser")
    ap.add_argument("--pack", action="store_true", help="refresh the copies inside the page and stop")
    args = ap.parse_args()
    if args.pack:
        return refresh()
    home = f"http://127.0.0.1:{args.port}/"
    page = home + quote(DOC.name)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        if not already_running(home):
            raise SystemExit(f"Port {args.port} is taken by another program. Try --port {args.port + 1}.")
        print("Already running:", page)
        if not args.no_open:
            webbrowser.open(page)
        return
    refresh()
    print("Editing", DOC.name)
    print("Open   ", page)
    print("Stop with Ctrl+C", flush=True)
    if not args.no_open:
        webbrowser.open(page)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
