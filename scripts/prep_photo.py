#!/usr/bin/env python3
"""
prep_photo.py
Downloads the GitHub avatar (or accepts a local image), cleans the light
background to pure white, enhances contrast, and writes source-prepped.png.

Usage:
    python scripts/prep_photo.py                   # downloads GitHub avatar
    python scripts/prep_photo.py path/to/photo.png # uses local file
"""

import sys
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

AVATAR_URL = "https://avatars.githubusercontent.com/u/88252563?v=4"
OUT_FILE = Path(__file__).resolve().parent.parent / "source-prepped.png"


def load_source(path: str | None = None) -> Image.Image:
    if path and Path(path).exists():
        print(f"Loading local file: {path}")
        return Image.open(path).convert("RGB")
    print(f"Downloading avatar from {AVATAR_URL}...")
    resp = requests.get(AVATAR_URL, timeout=30)
    resp.raise_for_status()
    return Image.open(BytesIO(resp.content)).convert("RGB")


def prep_for_ascii(img: Image.Image) -> Image.Image:
    """
    Convert to high-contrast grayscale suitable for dark-on-white ASCII mapping.
    Pushes light warm watercolor background to pure white while preserving dark
    ink outlines and colored subject shading.
    """
    w, h = img.size
    rgb = img.load()
    gray = Image.new("L", (w, h), 255)
    gp = gray.load()

    for y in range(h):
        for x in range(w):
            r, g, b = rgb[x, y]
            lum = int(0.299 * r + 0.587 * g + 0.114 * b)
            # Detect warm/light watercolor background (white, cream, yellow-orange wash)
            is_warm_bg = (r > 185 and g > 150 and b > 80 and (r - b) < 145 and lum > 162)
            is_near_white = (lum > 212 and max(r, g, b) - min(r, g, b) < 38)
            if is_warm_bg or is_near_white:
                gp[x, y] = 255
            else:
                # Deepen subject tones so blue/red/gray details render crisp in ASCII
                gp[x, y] = max(0, min(255, int(lum * 0.85)))

    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.35)
    gray = gray.filter(ImageFilter.SHARPEN)
    return gray


def main():
    source_path = sys.argv[1] if len(sys.argv) > 1 else None
    img = load_source(source_path)
    prepped = prep_for_ascii(img)
    prepped.save(OUT_FILE)
    print(f"Saved -> {OUT_FILE}  ({prepped.size[0]}x{prepped.size[1]})")


if __name__ == "__main__":
    main()
