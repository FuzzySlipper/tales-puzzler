#!/usr/bin/env python3
"""Deterministic Hearthwood Storybook P1/M2 art batch for Road We Took.

Adds the sprites the first-year (M2) systems need and nothing else:
  - prop_wood_bundle / prop_berry_basket      recipe outputs
  - prop_well / prop_bench / prop_cottage     village hub stub
  - icon_hearth_charm                         the first charm
  - source/generated/road_p1_style_board.png  review contact sheet

Everything is drawn at native 32x32 from the same thirteen-colour palette as
P0, with hard alpha and a one-pixel ink contour. The generator has no clock,
filesystem state, or unseeded randomness.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

import generate_p0 as p0

MODULE = p0.MODULE
OUT_PROPS = MODULE / "objects" / "props"
OUT_UI = MODULE / "ui"
PROOF_PATH = MODULE / "source" / "generated" / "road_p1_style_board.png"

INK = p0.INK
PLUM = p0.PLUM
MOSS_DEEP = p0.MOSS_DEEP
MOSS = p0.MOSS
MEADOW = p0.MEADOW
CREAM = p0.CREAM
OCHRE = p0.OCHRE
TERRACOTTA = p0.TERRACOTTA
BERRY = p0.BERRY
HONEY = p0.HONEY
TEAL = p0.TEAL
STONE = p0.STONE
PARCHMENT = p0.PARCHMENT


def ring(canvas: p0.Canvas, cx: float, cy: float, rx: float, ry: float, color, thickness: int = 1):
    """Draw an outlined ellipse without importing a separate rasterizer."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            outer = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            inner = ((x - cx) / max(rx - thickness, 0.01)) ** 2 + ((y - cy) / max(ry - thickness, 0.01)) ** 2
            if outer <= 1.0 and inner > 1.0:
                canvas.put(x, y, color)


def prop_wood_bundle() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Three logs stacked log-cabin style, kept deliberately chunky at 32 px.
    for (x0, x1, y0, y1) in ((3, 28, 23, 28), (5, 26, 17, 22), (8, 24, 11, 16)):
        c.rect(x0, y0, x1, y1, OCHRE)
        c.rect(x0, y0, x1, y0 + 1, HONEY)
        c.rect(x0 + 1, y1 - 1, x1, y1, TERRACOTTA)
        c.rect(x0, y0, x0 + 2, y1, CREAM)
        c.ellipse(x1 - 1, (y0 + y1) / 2, 2.2, 2.6, CREAM)
        c.ellipse(x1 - 1, (y0 + y1) / 2, 1.2, 1.6, TERRACOTTA)
        c.put(x1 - 2, (y0 + y1) // 2, INK)
    # Twine lashings and a tiny leaf sprig.
    for x in (11, 20):
        c.rect(x, 11, x + 1, 28, HONEY)
        c.rect(x + 1, 11, x + 1, 28, OCHRE)
        c.put(x, 12, CREAM)
        c.put(x, 25, TERRACOTTA)
    c.ascii(21, 7, (".em.", ".me.", "..m."))
    c.put(24, 7, MOSS)
    c.put(22, 6, MEADOW)
    c.ascii(4, 26, ("..m", ".me", "..m"))
    c.outline(INK)
    c.put(6, 24, CREAM)
    c.put(17, 18, HONEY)
    c.put(12, 24, HONEY)
    return c


def prop_berry_basket() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Handle arch.
    ring(c, 16, 15, 11.0, 10.5, OCHRE, 2)
    ring(c, 16, 15, 8.0, 7.5, OCHRE, 1)
    # Woven basket body.
    c.ellipse(16, 22, 10.0, 8.0, OCHRE)
    c.rect(6, 17, 26, 22, OCHRE)
    c.rect(6, 17, 26, 18, HONEY)
    c.ellipse(16, 25, 8.6, 6.0, TERRACOTTA)
    c.ellipse(16, 21.5, 9.0, 4.0, OCHRE)
    # Weave bands.
    for y in (19, 22, 25, 28):
        c.rect(7, y, 25, y, HONEY if y % 2 else TERRACOTTA)
    for x in range(8, 26, 3):
        c.rect(x, 19, x, 27, PLUM if x % 2 else TERRACOTTA)
    # Berries peeking above the rim.
    for (bx, by) in ((11, 15), (15, 13), (19, 14), (22, 16), (8, 17)):
        c.ellipse(bx, by, 2.3, 2.3, BERRY)
    # A cream cloth edge.
    c.rect(7, 16, 12, 17, CREAM)
    c.rect(12, 17, 20, 18, CREAM)
    c.put(8, 16, PARCHMENT)
    # Handle highlights.
    ring(c, 16, 15, 10.0, 9.5, HONEY, 1)
    c.outline(INK)
    for (bx, by) in ((11, 15), (15, 13), (19, 14), (22, 16), (8, 17)):
        c.put(bx - 1, by - 1, CREAM)
    c.put(14, 22, HONEY)
    c.put(22, 24, OCHRE)
    return c


def prop_well() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Stone kerb and dark mouth.
    c.ellipse(16, 25, 11.0, 5.2, STONE)
    c.rect(5, 25, 27, 29, STONE)
    c.ellipse(16, 24, 8.2, 3.4, PLUM)
    c.ellipse(16, 23.5, 6.4, 2.4, INK)
    c.ellipse(16, 22.0, 6.0, 1.8, TEAL)
    c.ellipse(16, 21.6, 4.4, 1.1, CREAM)
    # Stone courses.
    for x in (8, 13, 18, 23):
        c.rect(x, 26, x, 29, OCHRE)
    c.rect(13, 25, 19, 25, OCHRE)
    # Posts and shingled roof.
    c.rect(8, 10, 10, 23, OCHRE)
    c.rect(21, 10, 23, 23, OCHRE)
    c.rect(9, 11, 9, 22, HONEY)
    c.rect(9, 21, 22, 21, TERRACOTTA)
    c.ascii(3, 4, (
        "..............tttt..............",
        "............tttttttt............",
        "..........tttttttttttt..........",
        "........tttttttttttttttt........",
        "......tttttttttttttttttttt......",
        "....tttttttttttttttttttttttt....",
        "..tttttttttttttttttttttttttttt..",
    ))
    # Shingle lines.
    for y in (8, 11, 14, 17):
        c.rect(9 - (17 - y), y, 23 + (17 - y), y, OCHRE)
    # Rope and bucket.
    c.rect(16, 17, 16, 23, CREAM)
    c.rect(14, 22, 18, 26, OCHRE)
    c.rect(14, 22, 18, 23, HONEY)
    c.put(16, 25, INK)
    c.outline(INK)
    c.put(7, 5, HONEY)
    c.put(9, 27, CREAM)
    return c


def prop_bench() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Back slats.
    c.rect(4, 11, 27, 12, HONEY)
    c.rect(4, 15, 27, 16, OCHRE)
    c.rect(5, 12, 6, 20, OCHRE)
    c.rect(25, 12, 26, 20, OCHRE)
    # Seat.
    c.rect(3, 19, 28, 22, OCHRE)
    c.rect(3, 19, 28, 20, HONEY)
    c.rect(4, 23, 27, 23, TERRACOTTA)
    # Legs.
    for x in (6, 24):
        c.rect(x, 22, x + 1, 29, OCHRE)
        c.rect(x + 1, 22, x + 1, 29, TERRACOTTA)
    for x in (12, 18):
        c.rect(x, 22, x, 27, PLUM)
    # A little moss and a picnic leaf.
    c.ascii(21, 16, (".o.", "ooo"))
    c.ascii(5, 24, ("m.m", "mdm"))
    c.put(8, 14, CREAM)
    c.put(7, 20, CREAM)
    c.outline(INK)
    c.put(4, 21, CREAM)
    c.put(17, 20, HONEY)
    return c


def prop_cottage() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Chimney and smoke.
    c.rect(22, 4, 26, 13, TERRACOTTA)
    c.rect(22, 4, 26, 5, OCHRE)
    c.put(24, 2, CREAM)
    c.put(23, 1, PARCHMENT)
    # Cream plaster walls.
    c.rect(5, 14, 27, 29, CREAM)
    c.rect(5, 14, 27, 15, PARCHMENT)
    c.rect(5, 27, 27, 29, OCHRE)
    # Big thatched roof.
    c.ascii(1, 7, (
        "............tttttt............",
        "..........tttttttttt..........",
        "........tttttttttttttt........",
        "......tttttttttttttttttt......",
        "....tttttttttttttttttttttt....",
        "..tttttttttttttttttttttttttt..",
    ))
    # Thatch bands.
    for y in (10, 13, 16):
        c.rect(2, y, 30, y, OCHRE)
    # Door, window and flower box.
    c.rect(13, 21, 18, 29, OCHRE)
    c.rect(14, 22, 17, 28, OCHRE)
    c.rect(18, 22, 18, 28, TERRACOTTA)
    c.put(16, 26, HONEY)
    c.rect(21, 21, 26, 25, TEAL)
    c.rect(21, 21, 26, 22, INK)
    c.rect(23, 21, 23, 25, OCHRE)
    c.rect(21, 23, 26, 23, OCHRE)
    c.rect(20, 26, 27, 27, TERRACOTTA)
    c.put(21, 25, BERRY)
    c.put(24, 25, BERRY)
    c.put(26, 25, HONEY)
    # Stone step and moss.
    c.rect(11, 29, 20, 30, STONE)
    c.ascii(3, 27, ("m.m", "mdm"))
    c.ascii(28, 28, ("m", "d"))
    c.outline(INK)
    c.put(7, 15, CREAM)
    c.put(22, 15, PARCHMENT)
    return c


def icon_hearth_charm() -> p0.Canvas:
    c = p0.Canvas(32, 32)
    # Cord loop.
    ring(c, 16, 6, 4.0, 4.0, OCHRE, 2)
    c.rect(15, 9, 17, 12, OCHRE)
    # Wooden medallion.
    c.ellipse(16, 18, 12.2, 11.2, OCHRE)
    c.ellipse(16, 18, 10.6, 9.6, HONEY)
    c.ellipse(16, 18, 8.8, 7.8, TERRACOTTA)
    c.ellipse(15.2, 17.2, 7.2, 6.2, OCHRE)
    # A little hearth flame in the centre.
    c.ascii(11, 10, (
        "........",
        "....h...",
        "...hh...",
        "..hhh...",
        ".hhhhh..",
        ".hhchh..",
        "..hhh...",
        "...h....",
    ))
    c.rect(12, 18, 15, 19, OCHRE)
    c.put(12, 18, CREAM)
    # Blue/ink ring marks and highlights.
    c.put(6, 17, TEAL)
    c.put(25, 18, TEAL)
    c.put(9, 9, CREAM)
    c.put(10, 8, CREAM)
    c.put(23, 10, PARCHMENT)
    c.put(26, 22, PLUM)
    c.outline(INK)
    c.put(8, 20, HONEY)
    return c


P1_PROPS = [
    ("prop_wood_bundle", "wood_bundle.png", prop_wood_bundle),
    ("prop_berry_basket", "berry_basket.png", prop_berry_basket),
    ("prop_well", "well.png", prop_well),
    ("prop_bench", "bench.png", prop_bench),
    ("prop_cottage", "cottage.png", prop_cottage),
]

P1_ICONS = [
    ("icon_hearth_charm", "icon_hearth_charm.png", icon_hearth_charm),
]


def render_style_board() -> Image.Image:
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    f_title = p0._font(font_dir, "DejaVuSerif-Bold.ttf", 26)
    f_sub = p0._font(font_dir, "DejaVuSans.ttf", 12)
    f_name = p0._font(font_dir, "DejaVuSans-Bold.ttf", 11)
    f_small = p0._font(font_dir, "DejaVuSans.ttf", 10)
    f_mono = p0._font(font_dir, "DejaVuSansMono.ttf", 9)

    cols = 3
    cell_w, cell_h = 230, 196
    rows = math.ceil((len(P1_PROPS) + len(P1_ICONS)) / cols)
    width = 48 + cols * cell_w
    height = 112 + rows * cell_h
    img = Image.new("RGBA", (width, height), PARCHMENT + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width - 1, 58], fill=MOSS_DEEP)
    d.text((22, 12), "ROAD WE TOOK — P1 / M2 SPRITE BATCH", font=f_title, fill=CREAM)
    d.text((24, 39), "Hearthwood Storybook · recipe outputs, village props, first charm · 32 px native, shown at 4x", font=f_sub, fill=CREAM)
    d.text((24, 66), "PALETTE: 13 locked colours · hard alpha · 1 px ink · no copied material", font=f_small, fill=INK)

    all_items = [(name, fname, fn, "prop") for (name, fname, fn) in P1_PROPS]
    all_items += [(name, fname, fn, "icon") for (name, fname, fn) in P1_ICONS]
    for i, (name, fname, fn, kind) in enumerate(all_items):
        col = i % cols
        row = i // cols
        x = 24 + col * cell_w
        y = 88 + row * cell_h
        # checkerboard
        for yy in range(0, 128, 16):
            for xx in range(0, 128, 16):
                d.rectangle([x + xx, y + yy, x + xx + 15, y + yy + 15],
                            fill=CREAM if ((xx // 16 + yy // 16) % 2 == 0) else PARCHMENT)
        sprite = fn().to_image().resize((128, 128), Image.NEAREST)
        img.alpha_composite(sprite, (x, y))
        d.rectangle([x - 1, y - 1, x + 128, y + 128], outline=INK, width=1)
        d.text((x, y + 136), name, font=f_name, fill=INK)
        role = "village / shrine" if name in ("prop_well", "prop_bench", "prop_cottage") else (
            "charm icon" if kind == "icon" else "recipe output")
        d.text((x, y + 152), role, font=f_small, fill=PLUM)
        d.text((x, y + 167), f"{fname}  · 32×32  · {fn.__name__}", font=f_mono, fill=INK)

    d.text((24, height - 18), "Review gates: palette · silhouette · seam-free transparency · deterministic rerun · documented in PROVENANCE.md", font=f_small, fill=INK)
    return img


def main():
    for (name, fname, fn) in P1_PROPS:
        path = OUT_PROPS / fname
        p0.save_png(fn().to_image(), path)
        print(f"wrote {path.relative_to(MODULE.parent.parent)}")
    for (name, fname, fn) in P1_ICONS:
        path = OUT_UI / fname
        p0.save_png(fn().to_image(), path)
        print(f"wrote {path.relative_to(MODULE.parent.parent)}")
    board = render_style_board()
    p0.save_png(board, PROOF_PATH)
    print(f"wrote {PROOF_PATH.relative_to(MODULE.parent.parent)}  {board.size}")


if __name__ == "__main__":
    main()
