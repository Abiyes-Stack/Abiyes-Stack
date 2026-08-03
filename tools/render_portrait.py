#!/usr/bin/env python3
"""Turn the cleaned portrait into a self-drawing, single-color ASCII SVG."""

from __future__ import annotations

import html
import os
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "photo-ready.png"
OUTPUT = Path(os.environ.get("OUTPUT", ROOT / "portrait.svg"))
GLYPHS = " '.,:;~+*xXO#"
COLS = 48
ROWS = 46
WIDTH = 390
HEIGHT = 470
ACCENT = "#67e8f9"


def ascii_rows() -> list[str]:
    image = Image.open(SOURCE).convert("L")
    image = ImageOps.autocontrast(image, cutoff=1)
    image = ImageEnhance.Contrast(image).enhance(1.35)
    image = image.resize((COLS, ROWS), Image.Resampling.LANCZOS)

    output: list[str] = []
    for y in range(ROWS):
        chars = []
        for x in range(COLS):
            darkness = (255 - image.getpixel((x, y))) / 255
            index = round((darkness**0.88) * (len(GLYPHS) - 1))
            chars.append(GLYPHS[index])
        output.append("".join(chars))
    return output


def render() -> None:
    preview = os.environ.get("PREVIEW") == "1"
    x = 25
    y_start = 66
    row_height = 8.45
    font_size = 8.6
    art_width = 340
    rows = ascii_rows()

    clips = []
    text_rows = []
    for index, row in enumerate(rows):
        baseline = y_start + index * row_height
        clip_id = f"reveal-{index}"
        if preview:
            clip_body = f'<rect x="{x}" y="{baseline - font_size:.2f}" width="{art_width}" height="{row_height + 1:.2f}" />'
        else:
            begin = index * 0.036
            clip_body = (
                f'<rect x="{x}" y="{baseline - font_size:.2f}" width="0" height="{row_height + 1:.2f}">'
                f'<animate attributeName="width" from="0" to="{art_width}" begin="{begin:.3f}s" dur="0.34s" fill="freeze" />'
                "</rect>"
            )
        clips.append(f'<clipPath id="{clip_id}">{clip_body}</clipPath>')
        text_rows.append(
            f'<text x="{x}" y="{baseline:.2f}" clip-path="url(#{clip_id})" '
            f'fill="{ACCENT}" font-size="{font_size}" xml:space="preserve">{html.escape(row)}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">Animated ASCII portrait of Samuel Manson</title>
  <desc id="desc">A monochrome portrait draws itself one row at a time in a terminal window.</desc>
  <defs>{''.join(clips)}</defs>
  <rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="12" fill="#0b1220" stroke="#22324e" stroke-width="2" />
  <path d="M1 39H{WIDTH - 1}" stroke="#22324e" />
  <circle cx="18" cy="20" r="5" fill="#fb7185" />
  <circle cx="36" cy="20" r="5" fill="#fbbf24" />
  <circle cx="54" cy="20" r="5" fill="#34d399" />
  <text x="195" y="24" text-anchor="middle" fill="#64748b" font-size="11">portrait://samuel</text>
  <g font-family="monospace">{''.join(text_rows)}</g>
</svg>
'''
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    render()
