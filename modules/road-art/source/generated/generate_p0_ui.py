#!/usr/bin/env python3
"""Generate the Hearthwood P0 interface pieces: panel, frame, button, icon."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
INK = (0x3B, 0x2A, 0x2A, 0xFF)
PLUM = (0x4B, 0x3A, 0x52, 0xFF)
MOSS = (0x6E, 0x9B, 0x66, 0xFF)
MOSS_DEEP = (0x35, 0x5C, 0x46, 0xFF)
CREAM = (0xF6, 0xE5, 0xB4, 0xFF)
OCHRE = (0xD9, 0xA4, 0x5B, 0xFF)
HONEY = (0xF2, 0xB8, 0x4B, 0xFF)
PAPER = (0xF3, 0xE2, 0xC0, 0xFF)


def save(image: Image.Image, relative: str) -> None:
    destination = ROOT / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination)
    print(f"wrote {destination.relative_to(ROOT)}  ({image.width}x{image.height})")


def panel() -> Image.Image:
    image = Image.new("RGBA", (32, 32), INK)
    pixels = image.load()
    for oy in (0, 16):
        for ox in (0, 16):
            # A tiny plum leaf and a honey pin in each 16px cell.
            leaf = [(8, 6), (7, 7), (8, 7), (9, 7), (8, 8)]
            for x, y in leaf:
                pixels[ox + x, oy + y] = PLUM
            pixels[ox + 12, oy + 4] = HONEY
            pixels[ox + 4, oy + 12] = MOSS_DEEP
            pixels[ox + 13, oy + 12] = MOSS_DEEP
    return image


def frame() -> Image.Image:
    image = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, 23, 23), radius=4, outline=INK, width=4)
    draw.rounded_rectangle((2, 2, 21, 21), radius=3, outline=OCHRE, width=2)
    draw.rounded_rectangle((4, 4, 19, 19), radius=2, outline=HONEY, width=1)
    return image


def button() -> Image.Image:
    image = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, 11, 11), radius=3, fill=MOSS, outline=INK, width=1)
    draw.line((3, 2, 8, 2), fill=CREAM, width=1)
    draw.line((2, 9, 9, 9), fill=MOSS_DEEP, width=1)
    return image


def icon_wanderlight() -> Image.Image:
    image = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    # A little lantern-sun: a honey disc with four beams and a steady core.
    for a, b in [((11, 2), (11, 5)), ((11, 18), (11, 21)), ((2, 11), (5, 11)), ((18, 11), (21, 11))]:
        draw.line((a, b), fill=OCHRE, width=1)
    draw.ellipse((5, 5, 18, 18), fill=HONEY, outline=OCHRE, width=1)
    draw.rectangle((10, 8, 13, 15), fill=CREAM)
    draw.line((10, 8, 13, 8), fill=OCHRE, width=1)
    draw.line((10, 15, 13, 15), fill=OCHRE, width=1)
    draw.point((11, 10), fill=OCHRE)
    draw.point((12, 12), fill=OCHRE)
    return image


def main() -> None:
    save(panel(), "ui/hearthwood_panel.png")
    save(frame(), "ui/hearthwood_frame.png")
    save(button(), "ui/hearthwood_button.png")
    save(icon_wanderlight(), "ui/icon_wanderlight.png")


if __name__ == "__main__":
    main()
