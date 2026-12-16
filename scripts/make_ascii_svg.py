#!/usr/bin/env python3
"""
make_ascii_svg.py
Converts source-prepped.png into a monochrome self-typing ASCII art SVG.
Each row wipes left-to-right with a cursor block, staggered top to bottom.
The animation plays once and freezes — no looping.
"""

from pathlib import Path
from PIL import Image

SOURCE = Path(__file__).resolve().parent.parent / "source-prepped.png"
OUT_FILE = Path(__file__).resolve().parent.parent / "avi-ascii.svg"

RAMP = " .`':-=+*cs#%@"

COLS = 100
ROWS = 53

CHAR_W = 6.6
CHAR_H = 11.0
FONT_SIZE = 10
TEXT_COLOR = "#b0b8c4"
BG_COLOR = "#0d1117"
CURSOR_COLOR = "#39d353"

ROW_WIPE_DURATION = 0.6
ROW_STAGGER = 0.04
CURSOR_WIDTH = CHAR_W * 2


def load_and_sample(path: Path) -> list[list[int]]:
    img = Image.open(path).convert("L")
    img = img.resize((COLS, ROWS), Image.Resampling.LANCZOS)
    pixels = list(img.getdata())
    return [pixels[r * COLS:(r + 1) * COLS] for r in range(ROWS)]


def brightness_to_char(brightness: int) -> str:
    idx = int((255 - brightness) / 255 * (len(RAMP) - 1))
    idx = max(0, min(len(RAMP) - 1, idx))
    return RAMP[idx]


def escape_xml(ch: str) -> str:
    if ch == "&":
        return "&amp;"
    if ch == "<":
        return "&lt;"
    if ch == ">":
        return "&gt;"
    if ch == '"':
        return "&quot;"
    if ch == "'":
        return "&apos;"
    return ch


def build_svg(grid: list[list[int]]) -> str:
    svg_w = COLS * CHAR_W + 20
    svg_h = ROWS * CHAR_H + 20

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{svg_w:.1f}" height="{svg_h:.1f}" '
        f'viewBox="0 0 {svg_w:.1f} {svg_h:.1f}">'
    )
    parts.append(f'<rect width="{svg_w:.1f}" height="{svg_h:.1f}" fill="{BG_COLOR}"/>')

    parts.append('<defs>')
    for r in range(ROWS):
        clip_id = f"clip-row-{r}"
        row_w = COLS * CHAR_W
        row_y = 6 + r * CHAR_H
        begin_time = r * ROW_STAGGER

        parts.append(f'<clipPath id="{clip_id}">')
        parts.append(f'  <rect x="10" y="{row_y:.1f}" width="0" height="{CHAR_H + 2}">')
        parts.append(
            f'    <animate attributeName="width" '
            f'from="0" to="{row_w:.1f}" '
            f'dur="{ROW_WIPE_DURATION}s" '
            f'begin="{begin_time:.3f}s" '
            f'fill="freeze"/>'
        )
        parts.append('  </rect>')
        parts.append('</clipPath>')
    parts.append('</defs>')

    for r in range(ROWS):
        clip_id = f"clip-row-{r}"
        text_y = 6 + r * CHAR_H + FONT_SIZE
        begin_time = r * ROW_STAGGER

        row_text = "".join(escape_xml(brightness_to_char(grid[r][c])) for c in range(COLS))

        parts.append(f'<g clip-path="url(#{clip_id})">')
        parts.append(
            f'  <text x="10" y="{text_y:.1f}" '
            f'font-family="Menlo,Monaco,Consolas,\'Courier New\',monospace" '
            f'font-size="{FONT_SIZE}" '
            f'fill="{TEXT_COLOR}" '
            f'xml:space="preserve">{row_text}</text>'
        )
        parts.append('</g>')

        cursor_y = 6 + r * CHAR_H
        end_time = begin_time + ROW_WIPE_DURATION
        parts.append(
            f'<rect x="10" y="{cursor_y:.1f}" '
            f'width="{CURSOR_WIDTH:.1f}" height="{CHAR_H:.1f}" '
            f'fill="{CURSOR_COLOR}" opacity="0.85" rx="1">'
        )
        parts.append(
            f'  <animate attributeName="x" '
            f'from="10" to="{10 + COLS * CHAR_W:.1f}" '
            f'dur="{ROW_WIPE_DURATION}s" '
            f'begin="{begin_time:.3f}s" '
            f'fill="freeze"/>'
        )
        parts.append(
            f'  <animate attributeName="opacity" '
            f'from="0.85" to="0" '
            f'dur="0.15s" '
            f'begin="{end_time:.3f}s" '
            f'fill="freeze"/>'
        )
        parts.append('  <set attributeName="opacity" to="0" begin="0s" />')
        parts.append(f'  <set attributeName="opacity" to="0.85" begin="{begin_time:.3f}s" />')
        parts.append('</rect>')

    parts.append('</svg>')
    return '\n'.join(parts)


def main():
    if not SOURCE.exists():
        print(f"ERROR: {SOURCE} not found.")
        print("Run  python scripts/prep_photo.py  first to generate the prepped image.")
        raise SystemExit(1)

    grid = load_and_sample(SOURCE)
    print(f"Loaded {COLS}x{ROWS} grid from {SOURCE}")

    svg = build_svg(grid)
    OUT_FILE.write_text(svg, encoding="utf-8")
    print(f"Written -> {OUT_FILE}  ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
