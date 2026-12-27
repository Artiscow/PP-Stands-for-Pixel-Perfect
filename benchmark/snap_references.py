#!/usr/bin/env python3
"""Snap the four reference pictures to a true pixel grid at several widths.

    python3 benchmark/snap_references.py                  128, 192, 256 and 320 wide
    python3 benchmark/snap_references.py --widths 160 384  other widths

Writes to assets/snapped/:
    <name>-<width>.png   the snapped picture, one file pixel per art-pixel
    compare-<name>.png   original and all widths side by side, whole and in close-up

Each cell of the new grid takes the color most of that cell agrees on, picked from the
original, so nothing is blended and no new colors appear. The palette is left alone.
Needs numpy and Pillow.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parent.parent / "assets"
OUT = ASSETS / "snapped"
# close-ups as left, top, right, bottom, in fractions of the picture
REFS = {
    "boy": ("ref-boy.jpeg", [(0.30, 0.08, 0.62, 0.27), (0.60, 0.17, 0.84, 0.38)]),
    "katana": ("ref-katana.png", [(0.36, 0.25, 0.72, 0.47), (0.76, 0.11, 0.94, 0.31)]),
    "catgirl": ("ref-catgirl.png", [(0.16, 0.31, 0.44, 0.48), (0.52, 0.16, 0.74, 0.40)]),
    "deer": ("ref-deer.png", [(0.32, 0.11, 0.62, 0.32), (0.36, 0.00, 0.62, 0.12)]),
}
PANEL, GAP, HEAD = 640, 12, 44


def snap(im: np.ndarray, width: int) -> np.ndarray:
    H, W, _ = im.shape
    height = round(width * H / W)
    n = max(3, min(8, round(W / width)))  # sample points per cell, along each side
    xs = ((np.arange(width * n) + 0.5) * W / (width * n)).astype(int)
    ys = ((np.arange(height * n) + 0.5) * H / (height * n)).astype(int)
    out = np.empty((height, width, 3), np.uint8)
    for row in range(height):
        cell = im[ys[row * n:(row + 1) * n]][:, xs].reshape(n, width, n, 3)
        cell = cell.transpose(1, 0, 2, 3).reshape(width, n * n, 3)
        c = cell.astype(np.float32)
        apart = np.abs(c[:, :, None] - c[:, None]).sum(3)
        # every sample votes for the colors near its own; the best supported sample wins
        votes = (1 / (1 + (apart / 36) ** 2)).sum(2)
        out[row] = cell[np.arange(width), votes.argmax(1)]
    return out


def view(im: np.ndarray, box, width: int = PANEL) -> Image.Image:
    """Part of a picture at a fixed size, pixels kept square and hard-edged."""
    H, W, _ = im.shape
    x0, y0, x1, y1 = box
    height, s = round(width * (y1 - y0) * H / ((x1 - x0) * W)), 3
    xs = ((x0 + (np.arange(width * s) + 0.5) / (width * s) * (x1 - x0)) * W).astype(int)
    ys = ((y0 + (np.arange(height * s) + 0.5) / (height * s) * (y1 - y0)) * H).astype(int)
    big = im[ys][:, xs].reshape(height, s, width, s, 3)
    return Image.fromarray(big.mean((1, 3)).round().astype(np.uint8))


def make(job):
    name, widths = job
    file, crops = REFS[name]
    im = np.asarray(Image.open(ASSETS / file).convert("RGB"))
    H, W, _ = im.shape
    known = np.unique(im.reshape(-1, 3) @ np.array([65536, 256, 1]))
    columns, stats = [(f"ORIGINAL  {W} x {H}", im)], []
    for w in widths:
        small = snap(im, w)
        assert np.isin(small.reshape(-1, 3) @ np.array([65536, 256, 1]), known).all(), "a new color appeared"
        Image.fromarray(small).save(OUT / f"{name}-{w}.png", optimize=True)
        h = small.shape[0]
        back = small[np.arange(H) * h // H][:, np.arange(W) * w // W].astype(np.float32)
        off = np.abs(back - im)
        stats.append((w, h, 10 * np.log10(255 ** 2 / (off ** 2).mean()), 100 * (off.max(2) > 32).mean()))
        columns.append((f"{w} x {h}", small))

    font = ImageFont.load_default(size=26)
    rows = [[view(c, box) for _, c in columns] for box in [(0, 0, 1, 1)] + crops]
    size = (len(columns) * (PANEL + GAP) + GAP, HEAD + sum(r[0].height + GAP for r in rows))
    sheet = Image.new("RGB", size, "#0b0c14")
    draw = ImageDraw.Draw(sheet)
    for i, (title, _) in enumerate(columns):
        draw.text((GAP + i * (PANEL + GAP), 8), title, font=font, fill="#fbbf24" if i else "#d0d2e0")
    y = HEAD
    for r in rows:
        for i, p in enumerate(r):
            sheet.paste(p, (GAP + i * (PANEL + GAP), y))
        y += r[0].height + GAP
    sheet.save(OUT / f"compare-{name}.png", optimize=True)
    return name, stats


def main():
    ap = argparse.ArgumentParser(description="Snap the references to a true pixel grid.")
    ap.add_argument("--widths", type=int, nargs="+", default=[128, 192, 256, 320])
    args = ap.parse_args()
    if min(args.widths) < 16 or max(args.widths) > 832:
        ap.error("widths must be between 16 and 832, the width of the smallest reference")
    OUT.mkdir(exist_ok=True)
    print("picture   width   closeness   pixels clearly changed")
    with ProcessPoolExecutor(4) as pool:
        for name, stats in pool.map(make, [(n, sorted(set(args.widths))) for n in REFS]):
            for w, h, db, share in stats:
                print(f"{name:8} {w:4}×{h:<4} {db:6.1f} dB   {share:5.1f}%")


if __name__ == "__main__":
    main()
