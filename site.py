#!/usr/bin/env python3
"""Make the website version of the document in site/.

    python3 site.py

Cloudflare runs this after every push. The result is the page without its built-in copies,
which only a page opened from disk needs, together with support.js and the pictures the page uses.
"""
import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOC = ROOT / "PP Stands for Pixel Perfect.html"
OUT = ROOT / "site"
SHARE = "assets/share.png"  # shown when someone shares the link, 1200 x 630
ADDRESS = "https://pp.artiscow.workers.dev"  # the address of the website, such as "https://example.com"; link previews need it

NOT_FOUND = """<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found</title>
<style>body{margin:0;min-height:100vh;display:grid;place-content:center;gap:12px;padding:24px;background:#0b0c14;color:#d0d2e0;font:16px/1.6 monospace}a{color:#a78bfa}</style>
</head>
<body>
<p>There is no page at this address.</p>
<a href="/">Go to PP Stands for Pixel Perfect</a>
</body>
</html>
"""


def one(pattern: str, text: str) -> re.Match:
    found = list(re.finditer(pattern, text, re.S))
    if len(found) != 1:
        raise SystemExit(f"site.py expected one match for {pattern!r} in the document and found {len(found)}.")
    return found[0]


def main() -> None:
    page = DOC.read_text(encoding="utf-8")
    copies = one(r'<script type="text/plain" id="px-files">\n.*?</script>\n', page)
    page = page[:copies.start()] + page[copies.end():]

    title = html.unescape(one(r"<title>(.*?)</title>", page)[1])
    about = html.unescape(one(r'<meta name="description" content="(.*?)">', page)[1])
    tags = {"og:type": "article", "og:title": title, "og:description": about}
    if ADDRESS:
        tags.update({"og:url": ADDRESS + "/", "og:image": f"{ADDRESS}/{SHARE}", "og:image:width": "1200", "og:image:height": "630"})
    extra = "".join(f'<meta property="{k}" content="{html.escape(v)}">\n' for k, v in tags.items())
    if ADDRESS:
        extra += f'<meta name="twitter:card" content="summary_large_image">\n<link rel="canonical" href="{ADDRESS}/">\n'
    page = page.replace("</title>\n", "</title>\n" + extra, 1)

    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    (OUT / "index.html").write_text(page, encoding="utf-8")
    (OUT / "404.html").write_text(NOT_FOUND, encoding="utf-8")
    pictures = set(re.findall(r"assets/[\w./-]+\.(?:png|jpe?g|gif|webp)", page, re.I)) | {SHARE}
    for name in ["support.js", *sorted(pictures)]:
        if not (ROOT / name).is_file():
            raise SystemExit(f"The document uses {name}, but there is no such file.")
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, OUT / name)
    files = [f for f in OUT.rglob("*") if f.is_file()]
    print(f"site/ is ready: {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
