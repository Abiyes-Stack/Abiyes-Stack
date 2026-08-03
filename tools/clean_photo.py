#!/usr/bin/env python3
"""Remove a portrait background, balance contrast, and place it on white."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "assets" / "photo-ready.png"


def remove_background(image: Image.Image) -> Image.Image:
    """Use rembg when available, while keeping local iteration resilient."""
    try:
        from rembg import remove

        result = remove(image)
        if isinstance(result, bytes):
            from io import BytesIO

            result = Image.open(BytesIO(result))
        return result.convert("RGBA")
    except Exception as exc:  # rembg may need to download its model on first use
        print(f"warning: background removal skipped ({exc})")
        return image.convert("RGBA")


def improve_contrast(image: Image.Image) -> Image.Image:
    rgba = np.array(image.convert("RGBA"))
    gray = cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.8, tileGridSize=(8, 8))
    balanced = clahe.apply(gray)
    rgb = np.dstack((balanced, balanced, balanced))
    return Image.fromarray(np.dstack((rgb, rgba[:, :, 3])), "RGBA")


def prepare(source: Path, output: Path) -> None:
    image = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    subject = improve_contrast(remove_background(image))

    alpha = subject.getchannel("A")
    bbox = alpha.getbbox()
    if bbox:
        subject = subject.crop(bbox)

    canvas_size = (720, 840)
    subject.thumbnail((660, 800), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", canvas_size, "white")
    x = (canvas.width - subject.width) // 2
    y = canvas.height - subject.height
    canvas.alpha_composite(subject, (x, y))

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, optimize=True)
    print(f"wrote {output}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="source portrait (JPG or PNG)")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    prepare(args.source, args.output)


if __name__ == "__main__":
    main()
